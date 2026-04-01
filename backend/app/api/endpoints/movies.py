"""Movie/Title and dataset ingestion API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from urllib.parse import unquote
from app.db.config import get_db
from app.models.models import ContentTypeEnum, Title
from app.schemas.schemas import ApiResponseSchema
from app.api.endpoints.recommendations import CATALOG
from app.services.imdb_ingestion_service import ImdbIngestionError, ingest_imdb_catalog
from app.services.tmdb_ingestion_service import (
    TMDBIngestionError,
    ingest_tmdb_india_catalog,
    backfill_tmdb_original_language,
)

router = APIRouter(prefix="/movies", tags=["movies"])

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


def _normalize_language(language: str | None) -> str:
    if not language:
        return ""
    candidate = language.strip().lower()
    for canonical, aliases in LANGUAGE_ALIASES.items():
        if candidate in aliases:
            return canonical
    return candidate


def _title_matches_language(title: Title, preferred_languages: list[str]) -> bool:
    if not preferred_languages:
        return True

    normalized_preferences = {
        _normalize_language(language)
        for language in preferred_languages
        if _normalize_language(language)
    }
    meta = title.meta_info if isinstance(title.meta_info, dict) else {}

    original_language = _normalize_language(meta.get("original_language"))
    if original_language and original_language in normalized_preferences:
        return True

    language_codes = meta.get("language_codes") if isinstance(meta.get("language_codes"), list) else []
    return any(_normalize_language(str(code)) in normalized_preferences for code in language_codes)


def _top_people(rows: list[Title], role: str, limit: int) -> list[dict]:
    scores: dict[str, dict] = {}
    for row in rows:
        names = row.directors if role == "director" else row.cast
        if not names:
            continue
        rating = float(row.imdb_rating) if row.imdb_rating is not None else 0.0
        for raw_name in names:
            name = (raw_name or "").strip()
            if not name:
                continue
            entry = scores.setdefault(name, {"title_count": 0, "rating_sum": 0.0, "rated_count": 0})
            entry["title_count"] += 1
            if rating > 0:
                entry["rating_sum"] += rating
                entry["rated_count"] += 1

    ranked = []
    for name, data in scores.items():
        avg_rating = (data["rating_sum"] / data["rated_count"]) if data["rated_count"] else 0.0
        ranked.append(
            {
                "name": name,
                "title_count": data["title_count"],
                "avg_rating": round(avg_rating, 2),
            }
        )

    ranked.sort(key=lambda item: (item["avg_rating"], item["title_count"], item["name"]), reverse=True)
    return ranked[:limit]


def _top_people_from_catalog(role: str, limit: int) -> list[dict]:
    scores: dict[str, dict] = {}
    for item in CATALOG:
        names = item.get("directors", []) if role == "director" else item.get("cast", [])
        rating = float(item.get("rating") or 0.0)
        for raw_name in names:
            name = (raw_name or "").strip()
            if not name:
                continue
            entry = scores.setdefault(name, {"title_count": 0, "rating_sum": 0.0, "rated_count": 0})
            entry["title_count"] += 1
            if rating > 0:
                entry["rating_sum"] += rating
                entry["rated_count"] += 1

    ranked = []
    for name, data in scores.items():
        avg_rating = (data["rating_sum"] / data["rated_count"]) if data["rated_count"] else 0.0
        ranked.append(
            {
                "name": name,
                "title_count": data["title_count"],
                "avg_rating": round(avg_rating, 2),
            }
        )

    ranked.sort(key=lambda item: (item["avg_rating"], item["title_count"], item["name"]), reverse=True)
    return ranked[:limit]


def _catalog_item_to_movie_payload(item: dict) -> dict:
    return {
        "id": item.get("title_id"),
        "title": item.get("title"),
        "description": item.get("description") or "",
        "year": item.get("year"),
        "runtime": item.get("runtime"),
        "poster_url": None,
        "backdrop_url": None,
        "genres": item.get("genres") or [],
        "rating": item.get("rating"),
        "content_rating": item.get("content_rating"),
        "directors": item.get("directors") or [],
        "cast": item.get("cast") or [],
        "language": item.get("language"),
        "content_type": item.get("content_type"),
        "platforms": item.get("platforms") or [],
    }


def _title_to_payload(title: Title) -> dict:
    genres = []
    if isinstance(title.meta_info, dict):
        genres = title.meta_info.get("genres", []) or []
    if not genres:
        genres = title.tags or []

    release_year = title.release_date.year if title.release_date else None
    content_type = title.content_type.value if hasattr(title.content_type, "value") else str(title.content_type)

    return {
        "id": title.id,
        "title": title.title,
        "description": title.description,
        "year": release_year,
        "runtime": title.runtime_minutes,
        "poster_url": title.poster_url,
        "backdrop_url": title.backdrop_url,
        "genres": genres,
        "rating": title.imdb_rating,
        "content_rating": title.pin_code.value if title.pin_code else None,
        "directors": title.directors or [],
        "cast": title.cast or [],
        "language": (title.meta_info or {}).get("original_language") if isinstance(title.meta_info, dict) else None,
        "content_type": content_type,
        "platforms": [platform.name for platform in title.platforms],
    }


@router.post("/ingest/tmdb", response_model=ApiResponseSchema)
async def ingest_tmdb_dataset(
    request: dict,
    db: Session = Depends(get_db),
):
    """Ingest TMDB catalog scoped to India availability.

    Example body:
    {
      "pages_per_media_type": 300,
      "include_movies": true,
      "include_series": true,
      "region": "IN"
    }
    """
    pages_per_media_type = int(request.get("pages_per_media_type", 300))
    include_movies = bool(request.get("include_movies", True))
    include_series = bool(request.get("include_series", True))
    region = str(request.get("region", "IN")).upper()

    try:
        result = ingest_tmdb_india_catalog(
            db,
            pages_per_media_type=pages_per_media_type,
            include_movies=include_movies,
            include_series=include_series,
            region=region,
        )
    except TMDBIngestionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ApiResponseSchema(
        success=True,
        data={
            "source": result.source,
            "region": result.region,
            "pages_requested": result.pages_requested,
            "pages_processed": result.pages_processed,
            "fetched_items": result.fetched_items,
            "inserted_titles": result.inserted_titles,
            "updated_titles": result.updated_titles,
        },
        message="TMDB ingestion completed",
        timestamp=datetime.utcnow(),
    )


@router.post("/ingest/imdb", response_model=ApiResponseSchema)
async def ingest_imdb_dataset(
    request: dict,
    db: Session = Depends(get_db),
):
    """Ingest IMDb non-commercial dataset into local catalog.

    Example body:
    {
      "max_titles": 50000,
      "min_votes": 25,
      "include_movies": true,
      "include_series": true,
      "start_year_from": 1950
    }
    """
    max_titles = int(request.get("max_titles", 50000))
    min_votes = int(request.get("min_votes", 25))
    include_movies = bool(request.get("include_movies", True))
    include_series = bool(request.get("include_series", True))
    start_year_from = int(request.get("start_year_from", 1950))

    try:
        result = ingest_imdb_catalog(
            db,
            max_titles=max_titles,
            min_votes=min_votes,
            include_movies=include_movies,
            include_series=include_series,
            start_year_from=start_year_from,
        )
    except ImdbIngestionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ApiResponseSchema(
        success=True,
        data={
            "source": result.source,
            "fetched_titles": result.fetched_titles,
            "inserted_titles": result.inserted_titles,
            "updated_titles": result.updated_titles,
            "language_enriched_titles": result.language_enriched_titles,
        },
        message="IMDb ingestion completed",
        timestamp=datetime.utcnow(),
    )


@router.post("/ingest/tmdb/language-backfill", response_model=ApiResponseSchema)
async def backfill_tmdb_language(
    request: dict,
    db: Session = Depends(get_db),
):
    """Backfill original language for existing titles using TMDB find API.

    Example body:
    {
      "batch_size": 5000,
    "only_missing": true,
    "dry_run": false,
    "max_retries": 2,
    "request_delay_ms": 0
    }
    """
    batch_size = int(request.get("batch_size", 5000))
    only_missing = bool(request.get("only_missing", True))
    dry_run = bool(request.get("dry_run", False))
    max_retries = int(request.get("max_retries", 2))
    request_delay_ms = int(request.get("request_delay_ms", 0))

    try:
        result = backfill_tmdb_original_language(
            db,
            batch_size=batch_size,
            only_missing=only_missing,
            dry_run=dry_run,
            max_retries=max_retries,
            request_delay_ms=request_delay_ms,
        )
    except TMDBIngestionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ApiResponseSchema(
        success=True,
        data={
            "source": result.source,
            "scanned_titles": result.scanned_titles,
            "matched_titles": result.matched_titles,
            "updated_titles": result.updated_titles,
            "skipped_titles": result.skipped_titles,
            "failed_titles": result.failed_titles,
            "dry_run": dry_run,
            "only_missing": only_missing,
            "batch_size": batch_size,
            "max_retries": max_retries,
            "request_delay_ms": request_delay_ms,
        },
        message="TMDB language backfill completed",
        timestamp=datetime.utcnow(),
    )


@router.get("/dataset/stats", response_model=ApiResponseSchema)
async def dataset_stats(db: Session = Depends(get_db)):
    total_titles = db.query(Title).count()
    movie_count = db.query(Title).filter(Title.content_type == ContentTypeEnum.MOVIE).count()
    series_count = db.query(Title).filter(Title.content_type == ContentTypeEnum.SERIES).count()
    rows = db.query(Title.id, Title.meta_info).all()

    original_language_populated = 0
    language_codes_populated = 0
    for _, meta in rows:
        payload = meta if isinstance(meta, dict) else {}
        original_language = str(payload.get("original_language") or "").strip()
        language_codes = payload.get("language_codes") if isinstance(payload.get("language_codes"), list) else []

        if original_language:
            original_language_populated += 1
        if any(str(code).strip() for code in language_codes):
            language_codes_populated += 1

    return ApiResponseSchema(
        success=True,
        data={
            "total_titles": total_titles,
            "movies": movie_count,
            "series": series_count,
            "original_language_populated": original_language_populated,
            "language_codes_populated": language_codes_populated,
            "original_language_coverage_pct": round((original_language_populated / total_titles) * 100, 2)
            if total_titles
            else 0.0,
            "language_codes_coverage_pct": round((language_codes_populated / total_titles) * 100, 2)
            if total_titles
            else 0.0,
        },
        timestamp=datetime.utcnow(),
    )


@router.get("/people/top", response_model=ApiResponseSchema)
async def get_top_people(
    language: Optional[str] = None,
    limit: int = 12,
    db: Session = Depends(get_db),
):
    rows = db.query(Title).all()
    filtered = [row for row in rows if _title_matches_language(row, language)]

    safe_limit = max(1, min(limit, 30))
    top_directors = _top_people(filtered, "director", safe_limit)
    top_actors = _top_people(filtered, "actor", safe_limit)

    # IMDb ingestion may not include cast/directors; fallback to curated catalog to keep UI useful.
    if not top_directors and not top_actors:
        top_directors = _top_people_from_catalog("director", safe_limit)
        top_actors = _top_people_from_catalog("actor", safe_limit)

    return ApiResponseSchema(
        success=True,
        data={
            "language": language,
            "directors": top_directors,
            "actors": top_actors,
        },
        timestamp=datetime.utcnow(),
    )


@router.get("/people/{person_name}/titles", response_model=ApiResponseSchema)
async def get_titles_by_person(
    person_name: str,
    role: str = "director",
    language: Optional[str] = None,
    limit: int = 30,
    db: Session = Depends(get_db),
):
    normalized_role = (role or "director").strip().lower()
    if normalized_role not in {"director", "actor"}:
        raise HTTPException(status_code=400, detail="role must be 'director' or 'actor'")

    decoded_name = unquote(person_name).strip()
    if not decoded_name:
        raise HTTPException(status_code=400, detail="person_name is required")

    rows = db.query(Title).all()
    filtered = [row for row in rows if _title_matches_language(row, language)]

    matches: list[Title] = []
    for row in filtered:
        names = row.directors if normalized_role == "director" else row.cast
        names = names or []
        if any((name or "").strip().lower() == decoded_name.lower() for name in names):
            matches.append(row)

    matches.sort(key=lambda row: (row.imdb_rating or 0.0, row.release_date or datetime.min), reverse=True)
    safe_limit = max(1, min(limit, 100))

    if not matches:
        catalog_matches = []
        for item in CATALOG:
            names = item.get("directors", []) if normalized_role == "director" else item.get("cast", [])
            if any((name or "").strip().lower() == decoded_name.lower() for name in names):
                catalog_matches.append(item)
        catalog_matches.sort(key=lambda item: float(item.get("rating") or 0.0), reverse=True)
        fallback_titles = [_catalog_item_to_movie_payload(item) for item in catalog_matches[:safe_limit]]
        return ApiResponseSchema(
            success=True,
            data={
                "person_name": decoded_name,
                "role": normalized_role,
                "language": language,
                "titles": fallback_titles,
                "total": len(catalog_matches),
            },
            timestamp=datetime.utcnow(),
        )

    return ApiResponseSchema(
        success=True,
        data={
            "person_name": decoded_name,
            "role": normalized_role,
            "language": language,
            "titles": [_title_to_payload(row) for row in matches[:safe_limit]],
            "total": len(matches),
        },
        timestamp=datetime.utcnow(),
    )


@router.get("/search", response_model=ApiResponseSchema)
async def search_movies(
    query: str,
    genre: Optional[str] = None,
    min_rating: Optional[float] = None,
    year_from: Optional[int] = None,
    year_to: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """
    Search movies with filters
    
    Args:
        query: Search query (title, actor, director)
        genre: Filter by genre
        min_rating: Minimum IMDB rating
        year_from: Earliest release year
        year_to: Latest release year
        
    Returns:
        List of matching movies
    """
    rows = db.query(Title).all()
    results = [_title_to_payload(row) for row in rows]

    if query:
        q = query.lower()
        results = [m for m in results if q in (m["title"] or "").lower()]

    if genre:
        g = genre.lower()
        results = [m for m in results if any(g == x.lower() for x in (m.get("genres") or []))]

    if min_rating is not None:
        results = [m for m in results if (m.get("rating") or 0) >= min_rating]

    if year_from is not None:
        results = [m for m in results if (m.get("year") or 0) >= year_from]
    if year_to is not None:
        results = [m for m in results if (m.get("year") or 0) <= year_to]
    
    return ApiResponseSchema(
        success=True,
        data={
            "items": results,
            "total": len(results),
            "page": 1,
            "page_size": 20,
            "has_more": False,
        },
        timestamp=datetime.utcnow()
    )


@router.get("/{movie_id}", response_model=ApiResponseSchema)
async def get_movie_details(
    movie_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed information for a specific movie
    
    Args:
        movie_id: The movie's unique identifier
        
    Returns:
        Complete movie details
    """
    row = db.query(Title).filter(Title.id == movie_id).first()
    movie = _title_to_payload(row) if row else None
    
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    return ApiResponseSchema(
        success=True,
        data=movie,
        timestamp=datetime.utcnow()
    )


@router.get("/genre/{genre}", response_model=ApiResponseSchema)
async def get_movies_by_genre(
    genre: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    Get movies filtered by genre
    
    Args:
        genre: Genre to filter by
        limit: Maximum results
        
    Returns:
        List of movies in the specified genre
    """
    rows = db.query(Title).all()
    normalized = genre.lower()
    results = [
        _title_to_payload(row)
        for row in rows
        if any(normalized == g.lower() for g in ((_title_to_payload(row).get("genres") or [])))
    ][:limit]
    
    return ApiResponseSchema(
        success=True,
        data=results,
        timestamp=datetime.utcnow()
    )


@router.get("/trending", response_model=ApiResponseSchema)
async def get_trending_movies(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    Get trending/popular movies
    
    Args:
        limit: Maximum results
        
    Returns:
        List of trending movies
    """
    rows = (
        db.query(Title)
        .order_by(Title.imdb_rating.desc().nullslast(), Title.updated_at.desc())
        .limit(limit)
        .all()
    )
    return ApiResponseSchema(
        success=True,
        data=[_title_to_payload(row) for row in rows],
        timestamp=datetime.utcnow()
    )
