"""
Recommendation API Endpoints

Handles:
- Generating personalized recommendations
- Saving and retrieving recommendation sets
- Explanation generation
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import hashlib
from typing import List
from urllib.parse import quote_plus
from uuid import uuid4
from app.db.config import get_db
from app.models.models import User, RecommendationsLog, UserProfile, TitleFeedback, TitleRefinement, FeedbackTypeEnum, Title
from app.schemas.schemas import (
    RecommendationSchema,
    RecommendationsRequest,
    RecommendationsResponse,
    ApiResponseSchema,
)

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


LANGUAGE_ALIASES = {
    "english": {"english", "en"},
    "tamil": {"tamil", "ta"},
    "telugu": {"telugu", "te"},
    "hindi": {"hindi", "hi"},
    "malayalam": {"malayalam", "ml"},
    "kannada": {"kannada", "kn"},
    "japanese": {"japanese", "ja"},
    "korean": {"korean", "ko"},
    "spanish": {"spanish", "es"},
    "french": {"french", "fr"},
}

LANGUAGE_CODE_TO_NAME = {
    "en": "English",
    "ta": "Tamil",
    "te": "Telugu",
    "hi": "Hindi",
    "ml": "Malayalam",
    "kn": "Kannada",
    "ja": "Japanese",
    "ko": "Korean",
    "es": "Spanish",
    "fr": "French",
}

PLATFORM_ALIASES = {
    "netflix": {"netflix"},
    "prime video": {"prime video", "amazon prime", "amazon prime video", "prime"},
    "disney+ hotstar": {"disney+ hotstar", "hotstar", "disney hotstar", "disney+"},
    "jio cinema": {"jiocinema", "jio cinema"},
    "zee5": {"zee5"},
    "hulu": {"hulu"},
    "apple tv": {"apple tv", "apple tv+", "appletv"},
    "max": {"max", "hbo max", "hbomax"},
}


def _poster_url(title: str) -> str:
    return f"https://via.placeholder.com/300x450/121826/f3f4f6?text={quote_plus(title)}"


def _backdrop_url(title: str) -> str:
    return f"https://via.placeholder.com/1600x900/121826/f3f4f6?text={quote_plus(title)}"


def _user_tie_break(user_id: str, title_id: str) -> int:
    """Stable per-user tie break to avoid identical ordering across users with same scores."""
    digest = hashlib.sha256(f"{user_id}:{title_id}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16)


def _catalog_item(
    slug: str,
    title: str,
    genres: List[str],
    base_score: int,
    explanation: str,
    description: str,
    year: int,
    runtime: int,
    language: str,
    content_type: str,
    mood_tags: List[str],
    pace: str,
    complexity: int,
    platforms: List[str],
    directors: List[str],
    cast: List[str],
    rating: float,
    content_rating: str = "PG-13",
    mainstream: int = 3,
) -> dict:
    return {
        "slug": slug,
        "title_id": f"mov-{slug}",
        "title": title,
        "genres": genres,
        "base_score": base_score,
        "explanation": explanation,
        "description": description,
        "year": year,
        "runtime": runtime,
        "language": language,
        "content_type": content_type,
        "mood_tags": mood_tags,
        "pace": pace,
        "complexity": complexity,
        "platforms": platforms,
        "directors": directors,
        "cast": cast,
        "rating": rating,
        "content_rating": content_rating,
        "mainstream": mainstream,
    }


CATALOG = [
    _catalog_item("inception", "Inception", ["Sci-Fi", "Thriller", "Action"], 94,
                  "A mind-bending sci-fi thriller for viewers craving ambitious storytelling.",
                  "Dream-sharing espionage with layered plotting and big spectacle.", 2010, 148,
                  "English", "movie", ["cerebral", "thrilling", "dark"], "snappy", 5,
                  ["Netflix", "Prime Video"], ["Christopher Nolan"], ["Leonardo DiCaprio"], 8.8),
    _catalog_item("the-matrix", "The Matrix", ["Sci-Fi", "Action"], 92,
                  "Iconic sci-fi action with philosophical edge and kinetic momentum.",
                  "A hacker discovers reality is more unstable than it seems.", 1999, 136,
                  "English", "movie", ["cerebral", "thrilling", "rebellious"], "full-throttle", 4,
                  ["Max", "Prime Video"], ["The Wachowskis"], ["Keanu Reeves"], 8.7),
    _catalog_item("interstellar", "Interstellar", ["Sci-Fi", "Drama", "Adventure"], 91,
                  "Epic sci-fi drama for users who want scope, emotion, and wonder.",
                  "A cosmic search mission anchored by family and sacrifice.", 2014, 169,
                  "English", "movie", ["emotional", "cerebral", "epic"], "slow-burn", 5,
                  ["Prime Video", "Apple TV"], ["Christopher Nolan"], ["Matthew McConaughey"], 8.7),
    _catalog_item("dark-knight", "The Dark Knight", ["Action", "Crime", "Drama"], 93,
                  "Prestige blockbuster with dark tension and unforgettable conflict.",
                  "Batman faces chaos incarnate in a morally escalating showdown.", 2008, 152,
                  "English", "movie", ["dark", "intense", "gripping"], "snappy", 4,
                  ["Max", "Netflix"], ["Christopher Nolan"], ["Christian Bale"], 9.0),
    _catalog_item("parasite", "Parasite", ["Drama", "Thriller", "Comedy"], 90,
                  "Sharp, genre-bending social thriller with escalating tension.",
                  "A poor family infiltrates a wealthy household with escalating consequences.", 2019, 132,
                  "Korean", "movie", ["dark", "sharp", "surprising"], "steady", 4,
                  ["Hulu", "Prime Video"], ["Bong Joon-ho"], ["Song Kang-ho"], 8.5, "R", 2),
    _catalog_item("spirited-away", "Spirited Away", ["Animation", "Adventure", "Fantasy"], 90,
                  "Magical, imaginative adventure with warmth and visual wonder.",
                  "A young girl enters a mysterious spirit world and must find her way back.", 2001, 125,
                  "Japanese", "movie", ["warm", "magical", "emotional"], "steady", 3,
                  ["Max", "Netflix"], ["Hayao Miyazaki"], ["Rumi Hiiragi"], 8.6, "PG", 3),
    _catalog_item("get-out", "Get Out", ["Horror", "Thriller", "Mystery"], 87,
                  "Psychological thriller that hits hard if you want tension and bite.",
                  "A weekend visit turns into a slow, unnerving trap.", 2017, 104,
                  "English", "movie", ["intense", "sharp", "dark"], "snappy", 4,
                  ["Peacock", "Prime Video"], ["Jordan Peele"], ["Daniel Kaluuya"], 7.8, "R", 3),
    _catalog_item("coco", "Coco", ["Animation", "Family", "Adventure"], 88,
                  "Heartwarming animated adventure ideal for comfort and family viewing.",
                  "Music, memory, and family bond in a vibrant afterlife journey.", 2017, 105,
                  "English", "movie", ["warm", "uplifting", "family"], "steady", 2,
                  ["Disney+"], ["Lee Unkrich"], ["Anthony Gonzalez"], 8.4, "PG", 4),
    _catalog_item("whiplash", "Whiplash", ["Drama", "Music"], 89,
                  "High-pressure drama for nights when intensity feels welcome.",
                  "A driven student and ruthless mentor push obsession to the limit.", 2014, 107,
                  "English", "movie", ["intense", "focused", "emotional"], "full-throttle", 4,
                  ["Netflix", "Prime Video"], ["Damien Chazelle"], ["Miles Teller"], 8.5, "R", 3),
    _catalog_item("la-la-land", "La La Land", ["Romance", "Drama", "Music"], 86,
                  "Stylish romantic musical for users leaning toward aspirational emotion.",
                  "Two artists chase love and ambition in luminous Los Angeles.", 2016, 128,
                  "English", "movie", ["romantic", "uplifting", "emotional"], "steady", 3,
                  ["Netflix", "Prime Video"], ["Damien Chazelle"], ["Emma Stone"], 8.0, "PG-13", 4),
    _catalog_item("mad-max-fury-road", "Mad Max: Fury Road", ["Action", "Adventure", "Sci-Fi"], 89,
                  "Pure momentum for nights when you want adrenaline over patience.",
                  "A relentless chase across a desert wasteland with astonishing practical spectacle.", 2015, 120,
                  "English", "movie", ["thrilling", "adrenaline", "rebellious"], "full-throttle", 3,
                  ["Max", "Prime Video"], ["George Miller"], ["Charlize Theron"], 8.1, "R", 3),
    _catalog_item("grand-budapest-hotel", "The Grand Budapest Hotel", ["Comedy", "Drama", "Adventure"], 86,
                  "Quirky, witty, highly-designed storytelling for playful moods.",
                  "A concierge and lobby boy get tangled in art theft and old-world chaos.", 2014, 100,
                  "English", "movie", ["quirky", "light", "playful"], "snappy", 3,
                  ["Hulu", "Prime Video"], ["Wes Anderson"], ["Ralph Fiennes"], 8.1, "R", 2),
    _catalog_item("forrest-gump", "Forrest Gump", ["Drama", "Romance", "Comedy"], 88,
                  "Accessible comfort-classic with warmth, humor, and heart.",
                  "A simple man moves through decades of American history and personal loss.", 1994, 142,
                  "English", "movie", ["warm", "comfort", "emotional"], "steady", 2,
                  ["Paramount+", "Prime Video"], ["Robert Zemeckis"], ["Tom Hanks"], 8.8, "PG-13", 5),
    _catalog_item("blade-runner-2049", "Blade Runner 2049", ["Sci-Fi", "Drama", "Mystery"], 85,
                  "Atmospheric sci-fi noir for nights with attention to spare.",
                  "A future investigator uncovers a secret that threatens a fragile order.", 2017, 164,
                  "English", "movie", ["cerebral", "moody", "dark"], "slow-burn", 5,
                  ["Netflix", "Apple TV"], ["Denis Villeneuve"], ["Ryan Gosling"], 8.0, "R", 2),
    _catalog_item("arrival", "Arrival", ["Sci-Fi", "Drama", "Mystery"], 88,
                  "Elegant first-contact drama with emotion and intelligence.",
                  "A linguist races to decode alien communication before panic wins.", 2016, 116,
                  "English", "movie", ["cerebral", "emotional", "quiet"], "slow-burn", 4,
                  ["Netflix", "Prime Video"], ["Denis Villeneuve"], ["Amy Adams"], 7.9, "PG-13", 3),
    _catalog_item("knives-out", "Knives Out", ["Mystery", "Comedy", "Crime"], 87,
                  "Clever crowd-pleaser that balances suspense with fun energy.",
                  "A detective investigates a wealthy family after a suspicious death.", 2019, 130,
                  "English", "movie", ["playful", "sharp", "surprising"], "snappy", 3,
                  ["Netflix", "Prime Video"], ["Rian Johnson"], ["Daniel Craig"], 7.9, "PG-13", 4),
    _catalog_item("little-women", "Little Women", ["Drama", "Romance"], 84,
                  "Character-rich period drama with warmth and emotional clarity.",
                  "The March sisters navigate ambition, family, and adulthood.", 2019, 135,
                  "English", "movie", ["warm", "romantic", "emotional"], "steady", 3,
                  ["Netflix", "Prime Video"], ["Greta Gerwig"], ["Saoirse Ronan"], 7.8, "PG", 3),
    _catalog_item("everything-everywhere", "Everything Everywhere All at Once", ["Sci-Fi", "Comedy", "Drama"], 91,
                  "Chaotic, emotional multiverse ride for adventurous moods.",
                  "An overwhelmed woman gets pulled into absurd multiverse stakes.", 2022, 139,
                  "English", "movie", ["surprising", "emotional", "quirky"], "full-throttle", 4,
                  ["Prime Video", "Paramount+"], ["Daniels"], ["Michelle Yeoh"], 7.8, "R", 2),
    _catalog_item("the-bear", "The Bear", ["Drama", "Comedy"], 88,
                  "Fast, intense series for viewers open to sharp ensemble storytelling.",
                  "A chef returns home to rescue a chaotic sandwich shop.", 2022, 35,
                  "English", "series", ["intense", "sharp", "emotional"], "full-throttle", 4,
                  ["Hulu", "Disney+"], ["Christopher Storer"], ["Jeremy Allen White"], 8.6, "TV-MA", 4),
    _catalog_item("severance", "Severance", ["Sci-Fi", "Mystery", "Drama"], 89,
                  "Highly controlled mystery series for cerebral, high-attention nights.",
                  "Workers split their memories between office and personal life.", 2022, 50,
                  "English", "series", ["cerebral", "dark", "mysterious"], "slow-burn", 5,
                  ["Apple TV"], ["Ben Stiller"], ["Adam Scott"], 8.7, "TV-MA", 2),
    _catalog_item("only-murders", "Only Murders in the Building", ["Comedy", "Mystery"], 84,
                  "Easy, witty mystery series when you want something breezy but smart.",
                  "Three true-crime obsessives turn their apartment mystery into a podcast.", 2021, 35,
                  "English", "series", ["light", "playful", "sharp"], "snappy", 2,
                  ["Hulu", "Disney+"], ["John Hoffman"], ["Steve Martin"], 8.1, "TV-14", 4),
    _catalog_item("andor", "Andor", ["Sci-Fi", "Drama", "Action"], 88,
                  "Political, grounded sci-fi series for viewers who want tension with substance.",
                  "A reluctant rebel gets pulled deeper into organized resistance.", 2022, 48,
                  "English", "series", ["gripping", "dark", "cerebral"], "steady", 4,
                  ["Disney+"], ["Tony Gilroy"], ["Diego Luna"], 8.4, "TV-14", 3),
    _catalog_item("ted-lasso", "Ted Lasso", ["Comedy", "Drama", "Sports"], 83,
                  "Optimistic comfort series when you need something affirming and easy to sink into.",
                  "An upbeat American coach transforms a struggling football club.", 2020, 34,
                  "English", "series", ["uplifting", "warm", "comfort"], "steady", 1,
                  ["Apple TV"], ["Bill Lawrence"], ["Jason Sudeikis"], 8.8, "TV-14", 5),
    _catalog_item("beef", "Beef", ["Comedy", "Drama", "Thriller"], 86,
                  "Escalating dark dramedy for users who want modern emotional chaos.",
                  "A road-rage incident spirals into obsession and destruction.", 2023, 35,
                  "English", "series", ["dark", "sharp", "intense"], "snappy", 4,
                  ["Netflix"], ["Lee Sung Jin"], ["Steven Yeun"], 8.0, "TV-MA", 2),
    _catalog_item("paddington-2", "Paddington 2", ["Family", "Comedy", "Adventure"], 85,
                  "Pure comfort pick for family-safe, charming, low-friction viewing.",
                  "Paddington lands in trouble while trying to buy the perfect gift.", 2017, 103,
                  "English", "movie", ["warm", "comfort", "family"], "steady", 1,
                  ["Netflix", "Prime Video"], ["Paul King"], ["Ben Whishaw"], 7.8, "PG", 4),
    _catalog_item("mission-impossible-fallout", "Mission: Impossible - Fallout", ["Action", "Thriller", "Adventure"], 87,
                  "Clean action rush if you want precision, pace, and momentum.",
                  "Ethan Hunt races to contain global fallout from a mission gone wrong.", 2018, 147,
                  "English", "movie", ["thrilling", "adrenaline", "slick"], "full-throttle", 3,
                  ["Paramount+", "Prime Video"], ["Christopher McQuarrie"], ["Tom Cruise"], 7.7, "PG-13", 4),
    _catalog_item("past-lives", "Past Lives", ["Drama", "Romance"], 84,
                  "Quiet emotional drama for reflective, intimate moods.",
                  "Two childhood friends reconnect and measure the lives they chose.", 2023, 106,
                  "English", "movie", ["emotional", "quiet", "romantic"], "slow-burn", 3,
                  ["Prime Video", "Apple TV"], ["Celine Song"], ["Greta Lee"], 7.8, "PG-13", 2),
]


_MAX_CATALOG_ROWS = 5_000  # Hard cap – loads ~80x fewer rows than the full 88k catalog


def _build_catalog_from_db(
    db: Session,
    preferred_languages: List[str] | None = None,
) -> List[dict]:
    """Build a scoring-ready catalog from the DB.

    Strategy:
    - Always include the top *_MAX_CATALOG_ROWS* titles by IMDb rating (best quality).
    - When the user has preferred non-English languages, also pull up to
      *_MAX_CATALOG_ROWS* rows whose ``meta_info.original_language`` code matches,
      so niche-language content is never starved by the quality cap.
    - Deduplicates by title_id before returning.
    """
    from sqlalchemy import text as sa_text

    def _rows_to_catalog(rows: list) -> List[dict]:
        catalog: List[dict] = []
        for row in rows:
            meta = row.meta_info if isinstance(row.meta_info, dict) else {}
            genres = meta.get("genres") or row.tags or []
            content_type = row.content_type.value if hasattr(row.content_type, "value") else str(row.content_type)
            runtime = row.runtime_minutes or (45 if content_type == "series" else 120)
            rating = float(row.imdb_rating) if row.imdb_rating is not None else 7.0
            year = row.release_date.year if row.release_date else 0
            language_codes_raw = meta.get("language_codes") if isinstance(meta.get("language_codes"), list) else []
            language_codes = [str(code).strip().lower() for code in language_codes_raw if str(code).strip()]
            language = meta.get("original_language") or "unknown"
            if _normalize_language(language) in {"", "unknown"} and language_codes:
                fallback_code = language_codes[0]
                language = LANGUAGE_CODE_TO_NAME.get(fallback_code, "unknown")
            popularity = float(meta.get("popularity") or 0)

            mainstream = 3
            if popularity >= 300:
                mainstream = 5
            elif popularity >= 150:
                mainstream = 4
            elif popularity <= 50:
                mainstream = 2

            catalog.append(
                {
                    "slug": row.id.replace("tmdb-", ""),
                    "title_id": row.id,
                    "title": row.title,
                    "genres": genres,
                    "base_score": int(max(55, min(95, round(rating * 10)))),
                    "explanation": "Recommended from your personalized online catalog profile.",
                    "description": row.description or "",
                    "year": year,
                    "runtime": runtime,
                    "language": language,
                    "language_codes": language_codes,
                    "content_type": content_type,
                    "mood_tags": meta.get("mood_tags") or genres[:3],
                    "pace": meta.get("pace") or "steady",
                    "complexity": int(meta.get("complexity") or 3),
                    "platforms": [platform.name for platform in row.platforms] or ["TMDB India Catalog"],
                    "directors": row.directors or [],
                    "cast": row.cast or [],
                    "rating": rating,
                    "content_rating": row.pin_code.value if row.pin_code else "PG-13",
                    "mainstream": mainstream,
                }
            )
        return catalog

    # --- Primary pool: top rows by IMDb rating (ordered, capped) ---
    primary_rows = (
        db.query(Title)
        .order_by(Title.imdb_rating.desc().nullslast())
        .limit(_MAX_CATALOG_ROWS)
        .all()
    )
    catalog = _rows_to_catalog(primary_rows)
    seen_ids = {item["title_id"] for item in catalog}

    # --- Language supplement: fetch additional rows for non-English preferences ---
    if preferred_languages:
        non_english = [
            lang for lang in preferred_languages
            if _normalize_language(lang) not in {"english", "en", ""}
        ]
        for lang in non_english:
            lang_lower = _normalize_language(lang)
            iso_code = next(
                (k for k, v in LANGUAGE_CODE_TO_NAME.items() if v.lower() == lang_lower),
                lang_lower[:2],
            )
            # Pull rows whose primary language or language code metadata mentions the preference.
            lang_rows = (
                db.query(Title)
                .filter(
                    sa_text(
                        """
                        JSON_EXTRACT(meta_info, '$.original_language') = :lang_code
                        OR JSON_EXTRACT(meta_info, '$.language_codes') LIKE :lang_code_pattern
                        """
                    ).bindparams(
                        lang_code=iso_code,
                        lang_code_pattern=f'%\"{iso_code}\"%',
                    )
                )
                .order_by(Title.imdb_rating.desc().nullslast())
                .limit(_MAX_CATALOG_ROWS)
                .all()
            )
            for item in _rows_to_catalog(lang_rows):
                if item["title_id"] not in seen_ids:
                    catalog.append(item)
                    seen_ids.add(item["title_id"])

    return catalog


def _genre_similarity(item: dict, other: dict) -> int:
    return len(set(g.lower() for g in item["genres"]) & set(g.lower() for g in other["genres"]))


def _normalize_language(language: str | None) -> str:
    if not language:
        return ""
    candidate = language.strip().lower()
    for canonical, aliases in LANGUAGE_ALIASES.items():
        if candidate in aliases:
            return canonical
    return candidate


def _effective_item_language(
    item_language: str | None,
    item_language_codes: List[str] | None,
) -> str:
    normalized_primary = _normalize_language(item_language)
    if normalized_primary and normalized_primary != "unknown":
        return normalized_primary

    for code in item_language_codes or []:
        normalized_code = _normalize_language(str(code))
        if normalized_code and normalized_code != "unknown":
            return normalized_code

    return ""


def _normalize_platform(platform: str | None) -> str:
    if not platform:
        return ""
    candidate = platform.strip().lower()
    for canonical, aliases in PLATFORM_ALIASES.items():
        if candidate in aliases:
            return canonical
    return candidate


def _platform_overlap(item_platforms: List[str] | None, preferred_platforms: List[str]) -> bool:
    if not preferred_platforms:
        return True
    item_set = {_normalize_platform(platform) for platform in (item_platforms or []) if platform}
    preferred_set = {_normalize_platform(platform) for platform in preferred_platforms if platform}
    if not item_set or not preferred_set:
        return False
    return bool(item_set.intersection(preferred_set))


def _user_platforms(user: User) -> List[str]:
    subscriptions = getattr(user, "subscriptions", []) or []
    return [
        subscription.platform.name
        for subscription in subscriptions
        if subscription.is_active and subscription.platform and subscription.platform.name
    ]


def _language_matches(item_language: str | None, preferred_languages: List[str]) -> bool:
    if not preferred_languages:
        return True

    normalized_preferences = {_normalize_language(language) for language in preferred_languages if language}
    normalized_item_language = _normalize_language(item_language)
    return normalized_item_language in normalized_preferences


def _language_matches_with_codes(
    item_language: str | None,
    item_language_codes: List[str] | None,
    preferred_languages: List[str],
) -> bool:
    if not preferred_languages:
        return True

    normalized_preferences = {_normalize_language(language) for language in preferred_languages if language}
    if not normalized_preferences:
        return True

    effective_language = _effective_item_language(item_language, item_language_codes)
    if not effective_language:
        return False

    return effective_language in normalized_preferences


def _profile_languages(profile: UserProfile | None) -> List[str]:
    if not profile:
        return []
    if isinstance(profile.preferred_languages, list) and profile.preferred_languages:
        return [str(language) for language in profile.preferred_languages if str(language).strip()]
    if profile.language:
        return [profile.language]
    return []


def _score_item(item: dict, user_genres: List[str], user_content_types: List[str], user_platforms: List[str], psychometric: dict,
                liked_items: List[dict], disliked_items: List[dict], positive_feedback_items: List[dict],
                negative_feedback_items: List[dict], neutral_feedback_items: List[dict]) -> tuple[float, dict, str]:
    score = float(item["base_score"] - 18)
    components = {"base": float(item["base_score"])}
    genre_set = {genre.lower() for genre in user_genres}
    content_type_set = {content_type.lower() for content_type in user_content_types}

    genre_overlap = sum(1 for genre in item["genres"] if genre.lower() in genre_set)
    score += genre_overlap * 12
    components["genre_match"] = float(genre_overlap * 12)

    if content_type_set and item["content_type"].lower() in content_type_set:
        score += 8
        components["content_type_match"] = 8.0
    else:
        components["content_type_match"] = 0.0

    if user_platforms:
        preferred_set = {_normalize_platform(platform) for platform in user_platforms if platform}
        item_set = {_normalize_platform(platform) for platform in item.get("platforms", []) if platform}
        overlap_count = len(preferred_set.intersection(item_set))
        if overlap_count > 0:
            platform_bonus = min(12.0, 6.0 + (2.0 * overlap_count))
            score += platform_bonus
            components["platform_match"] = platform_bonus
        else:
            score -= 6.0
            components["platform_match"] = -6.0
    else:
        components["platform_match"] = 0.0

    for liked in liked_items:
        if liked["title_id"] == item["title_id"]:
            score += 30
        else:
            score += _genre_similarity(item, liked) * 4

    for disliked in disliked_items:
        if disliked["title_id"] == item["title_id"]:
            score -= 40
        else:
            score -= _genre_similarity(item, disliked) * 5

    for previous in positive_feedback_items:
        if previous["title_id"] != item["title_id"]:
            score += _genre_similarity(item, previous) * 3

    for previous in negative_feedback_items:
        if previous["title_id"] == item["title_id"]:
            score -= 50
        else:
            score -= _genre_similarity(item, previous) * 6

    for previous in neutral_feedback_items:
        if previous["title_id"] != item["title_id"]:
            score += _genre_similarity(item, previous) * 1

    energy = psychometric.get("energy-level")
    if energy in {"exhausted", "tired"}:
        if item["runtime"] <= 110:
            score += 6
        if any(tag in item["mood_tags"] for tag in ["warm", "comfort", "light"]):
            score += 10
        if item["complexity"] >= 4:
            score -= 10
    elif energy in {"energetic", "hyper"}:
        if any(genre in item["genres"] for genre in ["Action", "Thriller", "Adventure", "Sci-Fi"]):
            score += 10
        if item["pace"] == "full-throttle":
            score += 6

    emotional_vibe = psychometric.get("emotional-vibe")
    if emotional_vibe == "comfort" and any(tag in item["mood_tags"] for tag in ["warm", "comfort", "family"]):
        score += 12
    elif emotional_vibe == "laugh" and any(genre in item["genres"] for genre in ["Comedy", "Family"]):
        score += 12
    elif emotional_vibe == "inspired" and any(tag in item["mood_tags"] for tag in ["uplifting", "emotional"]):
        score += 10
    elif emotional_vibe == "thrilled" and any(tag in item["mood_tags"] for tag in ["thrilling", "adrenaline", "intense"]):
        score += 12
    elif emotional_vibe == "profound" and any(tag in item["mood_tags"] for tag in ["cerebral", "emotional"]):
        score += 12

    pace = psychometric.get("pace-craving")
    if pace and pace == item["pace"]:
        score += 10

    complexity = psychometric.get("narrative-complexity")
    if complexity == "simple" and item["complexity"] <= 2:
        score += 10
    elif complexity == "moderate" and item["complexity"] == 3:
        score += 8
    elif complexity == "complex" and item["complexity"] >= 4:
        score += 9
    elif complexity == "very-complex" and item["complexity"] == 5:
        score += 12

    discovery_mode = psychometric.get("discovery-mode")
    if discovery_mode == "comfort-pick":
        score += item["mainstream"] * 2
    elif discovery_mode == "deep-cut":
        score += (6 - item["mainstream"]) * 2
    elif discovery_mode == "surprise-me":
        score += max(0, 4 - item["mainstream"]) * 2

    time_commitment = psychometric.get("time-commitment")
    if time_commitment == "short":
        if item["runtime"] <= 110 or item["content_type"] == "series":
            score += 12
        else:
            score -= 10
    elif time_commitment == "medium":
        if 95 <= item["runtime"] <= 130 or item["content_type"] == "series":
            score += 8
    elif time_commitment == "long":
        if item["runtime"] >= 125:
            score += 8
    elif time_commitment == "binge" and item["content_type"] == "series":
        score += 10

    subtitles = psychometric.get("subtitle-readiness")
    if subtitles == "dub-only" and item["language"].lower() != "english":
        score -= 10
    elif subtitles == "bring-it-on" and item["language"].lower() != "english":
        score += 8

    watching_with = psychometric.get("watching-with")
    if watching_with in {"family", "kids"} and item["content_rating"] in {"PG", "G", "TV-14"}:
        score += 10
    elif watching_with == "partner" and any(tag in item["mood_tags"] for tag in ["romantic", "warm"]):
        score += 8
    elif watching_with == "friends" and any(genre in item["genres"] for genre in ["Comedy", "Action", "Adventure"]):
        score += 8

    reason = item["explanation"]
    if genre_overlap > 0:
        reason = f"Matches your {', '.join(user_genres[:2])} preferences with a strong stylistic fit."
    elif liked_items:
        reason = f"Builds on movies you reacted positively to, especially in tone and genre."
    elif emotional_vibe:
        reason = f"Fits your current {emotional_vibe.replace('-', ' ')} mood better than a generic top pick."

    return max(35.0, min(score, 99.0)), components, reason


# ==================== Screen 5: Generate Recommendations ====================

@router.post("", response_model=RecommendationsResponse)
async def generate_recommendations(
    request: RecommendationsRequest,
    db: Session = Depends(get_db)
):
    """
    POST /recommendations - Generate personalized recommendations
    
    Returns list of recommendations with match scores and explanations
    """
    # Load user
    user = db.query(User).filter(User.id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Load user profile for personalization
    user_profile = db.query(UserProfile).filter(UserProfile.user_id == request.user_id).first()
    user_genres = user_profile.favorite_genres if user_profile and user_profile.favorite_genres else []
    user_content_types = (
        user_profile.preferred_content_types
        if user_profile and user_profile.preferred_content_types
        else ["movie"]
    )
    user_platforms = _user_platforms(user)
    preferred_languages = _profile_languages(user_profile)
    psychometric_answers = user_profile.personality_profile if user_profile and user_profile.personality_profile else {}
    live_catalog = _build_catalog_from_db(db, preferred_languages=preferred_languages)
    active_catalog = live_catalog if live_catalog else CATALOG
    catalog_by_title_id = {item["title_id"]: item for item in active_catalog}

    refinement_records = db.query(TitleRefinement).filter(TitleRefinement.user_id == request.user_id).all()
    feedback_records = db.query(TitleFeedback).filter(TitleFeedback.user_id == request.user_id).all()
    shown_records = db.query(RecommendationsLog).filter(RecommendationsLog.user_id == request.user_id).all()

    liked_items = [
        catalog_by_title_id[record.title_id]
        for record in refinement_records
        if record.refinement_type == "like" and record.title_id in catalog_by_title_id
    ]
    disliked_items = [
        catalog_by_title_id[record.title_id]
        for record in refinement_records
        if record.refinement_type == "dislike" and record.title_id in catalog_by_title_id
    ]

    positive_feedback_items = [
        catalog_by_title_id[record.title_id]
        for record in feedback_records
        if record.title_id in catalog_by_title_id
        and record.feedback_type in {FeedbackTypeEnum.INTERESTED, FeedbackTypeEnum.ALREADY_WATCHED}
    ]
    neutral_feedback_items = [
        catalog_by_title_id[record.title_id]
        for record in feedback_records
        if record.title_id in catalog_by_title_id
        and record.feedback_type == FeedbackTypeEnum.WILL_WATCH_LATER
    ]
    negative_feedback_items = [
        catalog_by_title_id[record.title_id]
        for record in feedback_records
        if record.title_id in catalog_by_title_id
        and record.feedback_type == FeedbackTypeEnum.NOT_INTERESTED
    ]

    hard_excluded_ids = {record.title_id for record in feedback_records}
    hard_excluded_ids.update(
        record.title_id for record in refinement_records if record.refinement_type in {"like", "dislike"}
    )

    shown_ids = {record.title_id for record in shown_records} if request.exclude_previously_shown else set()

    candidates = [
        item for item in active_catalog
        if item["title_id"] not in hard_excluded_ids and item["title_id"] not in shown_ids
    ]

    language_filtered_candidates = [
        item
        for item in candidates
        if _language_matches_with_codes(
            item.get("language"),
            item.get("language_codes"),
            preferred_languages,
        )
    ]
    if preferred_languages:
        candidates = language_filtered_candidates

    platform_filtered_candidates = [
        item
        for item in candidates
        if _platform_overlap(item.get("platforms"), user_platforms)
    ]
    if user_platforms and platform_filtered_candidates:
        # Keep recommendation quality high but avoid returning empty for sparse catalogs.
        if len(platform_filtered_candidates) >= max(3, request.limit // 2):
            candidates = platform_filtered_candidates

    if len(candidates) < request.limit:
        refill_candidates = [
            item for item in active_catalog
            if item["title_id"] not in hard_excluded_ids
            and item["title_id"] not in shown_ids
            and _language_matches_with_codes(
                item.get("language"),
                item.get("language_codes"),
                preferred_languages,
            )
        ]
        if refill_candidates:
            candidates = refill_candidates
        elif request.exclude_previously_shown:
            # As a final fallback, allow previously shown titles so we can still return a full batch.
            candidates = [
                item for item in active_catalog
                if item["title_id"] not in hard_excluded_ids
                and _language_matches_with_codes(
                    item.get("language"),
                    item.get("language_codes"),
                    preferred_languages,
                )
            ]

    if not candidates:
        # Sparse-language catalogs can exhaust quickly once feedback/shown exclusions
        # are applied. Prefer returning relevant same-language repeats over an empty screen.
        candidates = [
            item
            for item in active_catalog
            if _language_matches_with_codes(
                item.get("language"),
                item.get("language_codes"),
                preferred_languages,
            )
        ]

    scored = []
    for item in candidates:
        match_score, components, explanation = _score_item(
            item,
            user_genres,
            user_content_types,
            user_platforms,
            psychometric_answers,
            liked_items,
            disliked_items,
            positive_feedback_items,
            negative_feedback_items,
            neutral_feedback_items,
        )
        scored.append({**item, "match_score": int(round(match_score)), "explanation": explanation, "components": components})

    scored.sort(
        key=lambda item: (
            item["match_score"],
            _user_tie_break(request.user_id, item["title_id"]),
        ),
        reverse=True,
    )
    top = scored[: max(1, request.limit)]

    # Convert to recommendation schemas
    recommendations = []

    for rank, rec in enumerate(top, start=1):
        rec_schema = RecommendationSchema(
            id=f"rec-{rec['slug']}-{rank}",
            title_id=rec["title_id"],
            title=rec["title"],
            match_score=rec["match_score"],
            rank=rank,
            explanation=rec["explanation"],
            description=rec["description"],
            year=rec["year"],
            runtime=rec["runtime"],
            poster_url=_poster_url(rec["title"]),
            backdrop_url=_backdrop_url(rec["title"]),
            genres=rec["genres"],
            rating=rec["rating"],
            content_rating=rec["content_rating"],
            directors=rec["directors"],
            cast=rec["cast"],
            language=rec["language"],
            platforms=rec["platforms"],
            components=rec["components"],
        )
        recommendations.append(rec_schema)
    
    # Save recommendations to database for tracking (one row per title)
    try:
        session_id = str(uuid4())
        for r in recommendations:
            rec_log = RecommendationsLog(
                id=str(uuid4()),
                user_id=request.user_id,
                title_id=r.title_id,
                match_score=float(r.match_score),
                rank_position=r.rank,
                recommendation_reason=r.explanation[:200] if r.explanation else None,
                algorithm_version="1.1.0-feedback-aware",
                session_id=session_id,
                was_shown=True,
            )
            db.add(rec_log)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Warning: Could not save recommendations log: {e}")
    
    return RecommendationsResponse(
        user_id=request.user_id,
        generated_at=datetime.utcnow(),
        recommendations=recommendations,
        total_count=len(recommendations)
    )


@router.post("/save", response_model=ApiResponseSchema)
async def save_recommendations(
    user_id: str,
    recommendations: List[dict],
    db: Session = Depends(get_db)
):
    """
    Save a set of recommendations for a user
    
    Args:
        user_id: The user's unique identifier
        recommendations: List of recommendations to save
        
    Returns:
        Saved recommendation set ID
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # In production, would save to database
    return ApiResponseSchema(
        success=True,
        data={"set_id": f"rec-set-{datetime.utcnow().timestamp()}"},
        timestamp=datetime.utcnow()
    )


@router.get("/saved", response_model=ApiResponseSchema)
async def get_saved_recommendations(
    user_id: str,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    Get user's saved recommendation sets
    
    Args:
        user_id: The user's unique identifier
        page: Page number for pagination
        limit: Results per page
        
    Returns:
        Paginated list of saved recommendations
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Mock pagination response
    return ApiResponseSchema(
        success=True,
        data={
            "items": [],
            "total": 0,
            "page": page,
            "page_size": limit,
            "has_more": False,
        },
        timestamp=datetime.utcnow()
    )



@router.get("/{recommendation_id}", response_model=ApiResponseSchema)
async def get_recommendation_set(
    recommendation_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific recommendation set by ID
    
    Args:
        recommendation_id: The recommendation set ID
        
    Returns:
        Full recommendation set with all details
    """
    # In production, would query database
    return ApiResponseSchema(
        success=True,
        data={},
        timestamp=datetime.utcnow()
    )
