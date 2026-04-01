"""IMDb public dataset ingestion service.

Downloads IMDb non-commercial TSV.gz datasets and builds a local catalog.
"""

from __future__ import annotations

import csv
import gzip
import os
import ssl
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Iterable
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.models import ContentTypeEnum, Platform, Title, TitlePlatformMap


IMDB_DATASET_BASE = os.getenv("IMDB_DATASET_BASE_URL", "https://datasets.imdbws.com")

# IMDb TSV rows (especially akas) can exceed Python's default CSV field limit.
csv.field_size_limit(10_000_000)

TITLE_BASICS_URL = f"{IMDB_DATASET_BASE}/title.basics.tsv.gz"
TITLE_RATINGS_URL = f"{IMDB_DATASET_BASE}/title.ratings.tsv.gz"
TITLE_AKAS_URL = f"{IMDB_DATASET_BASE}/title.akas.tsv.gz"

MOVIE_TYPES = {"movie", "tvMovie", "short"}
SERIES_TYPES = {"tvSeries", "tvMiniSeries"}


@dataclass
class ImdbIngestionResult:
    source: str
    fetched_titles: int
    inserted_titles: int
    updated_titles: int
    language_enriched_titles: int


class ImdbIngestionError(Exception):
    """Raised when IMDb ingestion fails."""


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _build_ssl_context() -> ssl.SSLContext:
    # Prefer certifi CA bundle for consistent cross-platform HTTPS validation.
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        pass

    if _env_flag("IMDB_ALLOW_INSECURE_SSL", False):
        return ssl._create_unverified_context()

    return ssl.create_default_context()


def _open_tsv_gz(url: str):
    try:
        response = urlopen(url, timeout=120, context=_build_ssl_context())
    except HTTPError as exc:
        raise ImdbIngestionError(f"IMDb dataset HTTP error {exc.code} for {url}") from exc
    except URLError as exc:
        raise ImdbIngestionError(f"IMDb dataset network error for {url}: {exc}") from exc

    try:
        gz = gzip.GzipFile(fileobj=response)
        return csv.DictReader((line.decode("utf-8", errors="replace") for line in gz), delimiter="\t")
    except Exception as exc:
        raise ImdbIngestionError(f"Failed to parse IMDb dataset stream for {url}") from exc


def _safe_int(value: str | None, fallback: int = 0) -> int:
    if not value or value == "\\N":
        return fallback
    try:
        return int(value)
    except ValueError:
        return fallback


def _safe_float(value: str | None, fallback: float = 0.0) -> float:
    if not value or value == "\\N":
        return fallback
    try:
        return float(value)
    except ValueError:
        return fallback


def _ensure_imdb_platform(db: Session) -> Platform:
    platform = db.query(Platform).filter(Platform.name == "IMDb Public Dataset").first()
    if platform:
        return platform

    platform = Platform(
        id=str(uuid4()),
        name="IMDb Public Dataset",
        is_active=True,
        priority_order=40,
    )
    db.add(platform)
    db.flush()
    return platform


def _selected_title_types(include_movies: bool, include_series: bool) -> set[str]:
    selected = set()
    if include_movies:
        selected.update(MOVIE_TYPES)
    if include_series:
        selected.update(SERIES_TYPES)
    return selected


def _load_top_rated_titles(min_votes: int, max_candidates: int) -> dict[str, tuple[float, int]]:
    scored: list[tuple[int, float, str]] = []
    for row in _open_tsv_gz(TITLE_RATINGS_URL):
        tconst = row.get("tconst")
        if not tconst:
            continue

        votes = _safe_int(row.get("numVotes"), 0)
        if votes < min_votes:
            continue

        rating = _safe_float(row.get("averageRating"), 0.0)
        scored.append((votes, rating, tconst))

    scored.sort(key=lambda row: row[0], reverse=True)
    top = scored[:max_candidates]
    return {tconst: (rating, votes) for votes, rating, tconst in top}


def _load_language_codes_for_titles(title_ids: set[str]) -> tuple[dict[str, set[str]], dict[str, str]]:
    languages_by_title: dict[str, set[str]] = {}
    original_language_by_title: dict[str, str] = {}
    for row in _open_tsv_gz(TITLE_AKAS_URL):
        title_id = row.get("titleId")
        if not title_id or title_id not in title_ids:
            continue

        language = row.get("language")

        if language and language != "\\N":
            normalized = language.lower()
            languages_by_title.setdefault(title_id, set()).add(normalized)
            if row.get("isOriginalTitle") == "1" and title_id not in original_language_by_title:
                original_language_by_title[title_id] = normalized

    return languages_by_title, original_language_by_title


def _iter_filtered_basics(
    *,
    selected_types: set[str],
    start_year_from: int,
    allowed_title_ids: set[str],
) -> Iterable[dict[str, Any]]:
    for row in _open_tsv_gz(TITLE_BASICS_URL):
        tconst = row.get("tconst")
        if not tconst or tconst not in allowed_title_ids:
            continue

        title_type = row.get("titleType")
        if not title_type or title_type not in selected_types:
            continue

        if row.get("isAdult") == "1":
            continue

        start_year = _safe_int(row.get("startYear"), 0)
        if start_year and start_year < start_year_from:
            continue

        genres_raw = row.get("genres")
        if not genres_raw or genres_raw == "\\N":
            genres = []
        else:
            genres = [genre.strip() for genre in genres_raw.split(",") if genre.strip()]

        payload = {
            "tconst": tconst,
            "title_type": title_type,
            "title": row.get("primaryTitle") or row.get("originalTitle") or "Untitled",
            "original_title": row.get("originalTitle") or row.get("primaryTitle") or "Untitled",
            "start_year": start_year,
            "runtime": _safe_int(row.get("runtimeMinutes"), 0),
            "genres": genres,
        }

        yield payload


def ingest_imdb_catalog(
    db: Session,
    *,
    max_titles: int,
    min_votes: int,
    include_movies: bool,
    include_series: bool,
    start_year_from: int,
) -> ImdbIngestionResult:
    selected_types = _selected_title_types(include_movies, include_series)
    if not selected_types:
        raise ImdbIngestionError("At least one content type must be enabled")

    max_titles = max(100, min(int(max_titles), 250000))
    min_votes = max(0, int(min_votes))

    platform = _ensure_imdb_platform(db)

    ratings = _load_top_rated_titles(min_votes=min_votes, max_candidates=min(max_titles * 10, 500000))
    if not ratings:
        return ImdbIngestionResult(
            source="imdb",
            fetched_titles=0,
            inserted_titles=0,
            updated_titles=0,
            language_enriched_titles=0,
        )

    basics = list(
        _iter_filtered_basics(
            selected_types=selected_types,
            start_year_from=start_year_from,
            allowed_title_ids=set(ratings.keys()),
        )
    )

    basics.sort(key=lambda item: ratings.get(item["tconst"], (0.0, 0))[1], reverse=True)
    basics = basics[:max_titles]

    if not basics:
        return ImdbIngestionResult(
            source="imdb",
            fetched_titles=0,
            inserted_titles=0,
            updated_titles=0,
            language_enriched_titles=0,
        )

    title_ids = {item["tconst"] for item in basics}
    language_codes, original_languages = _load_language_codes_for_titles(title_ids)

    inserted = 0
    updated = 0
    language_enriched = 0

    for item in basics:
        imdb_id = item["tconst"]
        if imdb_id not in ratings and min_votes > 0:
            continue

        rating, votes = ratings.get(imdb_id, (0.0, 0))
        title_id = f"imdb-{imdb_id}"

        existing = db.query(Title).filter(Title.id == title_id).first()
        languages = sorted(language_codes.get(imdb_id, set()))
        if languages:
            language_enriched += 1

        meta_info = {
            "source": "imdb",
            "imdb_id": imdb_id,
            "title_type": item["title_type"],
            "original_title": item["original_title"],
            "vote_count": votes,
            "original_language": original_languages.get(imdb_id),
            "language_codes": languages,
        }

        content_type = (
            ContentTypeEnum.SERIES if item["title_type"] in SERIES_TYPES else ContentTypeEnum.MOVIE
        )

        release_dt = None
        if item["start_year"] > 0:
            try:
                release_dt = datetime(item["start_year"], 1, 1)
            except ValueError:
                release_dt = None

        if existing:
            existing.title = item["title"]
            existing.description = existing.description or ""
            existing.content_type = content_type
            existing.release_date = release_dt
            existing.runtime_minutes = item["runtime"] or existing.runtime_minutes
            existing.imdb_rating = rating if rating > 0 else existing.imdb_rating
            existing.imdb_id = imdb_id
            existing.tags = item["genres"]
            existing.meta_info = meta_info
            existing.updated_at = datetime.utcnow()
            updated += 1
            title_row = existing
        else:
            title_row = Title(
                id=title_id,
                title=item["title"],
                description="",
                content_type=content_type,
                release_date=release_dt,
                runtime_minutes=item["runtime"] or (45 if content_type == ContentTypeEnum.SERIES else 120),
                imdb_rating=rating if rating > 0 else None,
                pin_code=None,
                poster_url=None,
                backdrop_url=None,
                trailer_url=None,
                imdb_id=imdb_id,
                tmdb_id=None,
                directors=[],
                writers=[],
                cast=[],
                tags=item["genres"],
                meta_info=meta_info,
            )
            db.add(title_row)
            inserted += 1

        mapping = db.query(TitlePlatformMap).filter(
            TitlePlatformMap.title_id == title_row.id,
            TitlePlatformMap.platform_id == platform.id,
        ).first()
        if not mapping:
            db.add(
                TitlePlatformMap(
                    id=str(uuid4()),
                    title_id=title_row.id,
                    platform_id=platform.id,
                    is_available=True,
                )
            )

    db.commit()

    return ImdbIngestionResult(
        source="imdb",
        fetched_titles=len(basics),
        inserted_titles=inserted,
        updated_titles=updated,
        language_enriched_titles=language_enriched,
    )
