"""TMDB ingestion service for large, India-accessible catalogs.

This service pulls movies/series from TMDB discover APIs with watch region set to India
and stores them into local DB tables (titles, platforms, title_platform_map).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
import os
import ssl
import time
from typing import Any
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from uuid import uuid4

from sqlalchemy import text as sa_text
from sqlalchemy.orm import Session

try:
    import certifi
except ImportError:  # pragma: no cover - dependency is listed but keep graceful fallback.
    certifi = None

from app.models.models import ContentTypeEnum, Platform, Title, TitlePlatformMap


TMDB_BASE_URL = "https://api.themoviedb.org/3"
DEFAULT_REGION = "IN"


@dataclass
class IngestionResult:
    source: str
    region: str
    pages_requested: int
    pages_processed: int
    fetched_items: int
    inserted_titles: int
    updated_titles: int


@dataclass
class LanguageBackfillResult:
    source: str
    scanned_titles: int
    matched_titles: int
    updated_titles: int
    skipped_titles: int
    failed_titles: int


class TMDBIngestionError(Exception):
    """Raised when TMDB ingestion cannot proceed."""


def _tmdb_api_key() -> str:
    key = os.getenv("TMDB_API_KEY", "").strip()
    if not key:
        raise TMDBIngestionError("TMDB_API_KEY is not configured")
    return key


def _tmdb_ssl_context() -> ssl.SSLContext | None:
    allow_insecure = os.getenv("TMDB_ALLOW_INSECURE_SSL", "").strip().lower()
    if allow_insecure in {"1", "true", "yes", "on"}:
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        return context

    if certifi is not None:
        return ssl.create_default_context(cafile=certifi.where())

    # Fallback to system CA store if certifi is unavailable.
    return ssl.create_default_context()


def _fetch_json(path: str, params: dict[str, Any]) -> dict[str, Any]:
    key = _tmdb_api_key()
    query = urlencode({**params, "api_key": key})
    url = f"{TMDB_BASE_URL}{path}?{query}"
    ssl_context = _tmdb_ssl_context()

    try:
        with urlopen(url, timeout=30, context=ssl_context) as response:
            payload = response.read().decode("utf-8")
            return json.loads(payload)
    except HTTPError as exc:
        raise TMDBIngestionError(f"TMDB HTTP error {exc.code} for {path}") from exc
    except URLError as exc:
        raise TMDBIngestionError(f"TMDB network error for {path}: {exc}") from exc


def _genres_by_media_type(media_type: str) -> dict[int, str]:
    endpoint = "/genre/movie/list" if media_type == "movie" else "/genre/tv/list"
    payload = _fetch_json(endpoint, {"language": "en-US"})
    return {genre["id"]: genre["name"] for genre in payload.get("genres", [])}


def _safe_year(date_str: str | None) -> int:
    if not date_str:
        return 0
    try:
        return int(date_str[:4])
    except (TypeError, ValueError):
        return 0


def _tmdb_title_id(media_type: str, tmdb_id: int) -> str:
    return f"tmdb-{media_type}-{tmdb_id}"


def _poster_url(path: str | None) -> str | None:
    if not path:
        return None
    return f"https://image.tmdb.org/t/p/w500{path}"


def _backdrop_url(path: str | None) -> str | None:
    if not path:
        return None
    return f"https://image.tmdb.org/t/p/original{path}"


def _ensure_platform(db: Session, name: str) -> Platform:
    platform = db.query(Platform).filter(Platform.name == name).first()
    if platform:
        return platform

    platform = Platform(
        id=str(uuid4()),
        name=name,
        is_active=True,
        priority_order=50,
    )
    db.add(platform)
    return platform


def _upsert_title(
    db: Session,
    *,
    media_type: str,
    raw_item: dict[str, Any],
    genres_map: dict[int, str],
    region: str,
) -> tuple[bool, Title]:
    tmdb_id = raw_item.get("id")
    if not tmdb_id:
        raise TMDBIngestionError("TMDB payload missing id")

    title_id = _tmdb_title_id(media_type, int(tmdb_id))
    existing = db.query(Title).filter(Title.id == title_id).first()

    title_name = raw_item.get("title") or raw_item.get("name") or f"TMDB {tmdb_id}"
    description = raw_item.get("overview") or ""
    release_date = raw_item.get("release_date") or raw_item.get("first_air_date")
    release_dt = None
    if release_date:
        try:
            release_dt = datetime.fromisoformat(release_date)
        except ValueError:
            release_dt = None

    genre_names = [genres_map[g] for g in raw_item.get("genre_ids", []) if g in genres_map]
    popularity = float(raw_item.get("popularity") or 0.0)
    vote_avg = float(raw_item.get("vote_average") or 0.0)
    vote_count = int(raw_item.get("vote_count") or 0)
    language = raw_item.get("original_language") or "und"

    meta_info = {
        "source": "tmdb",
        "watch_region": region,
        "genres": genre_names,
        "original_title": raw_item.get("original_title") or raw_item.get("original_name"),
        "original_language": language,
        "popularity": popularity,
        "vote_count": vote_count,
    }

    if existing:
        existing.title = title_name
        existing.description = description
        existing.content_type = ContentTypeEnum.MOVIE if media_type == "movie" else ContentTypeEnum.SERIES
        existing.release_date = release_dt
        existing.runtime_minutes = existing.runtime_minutes or (120 if media_type == "movie" else 45)
        existing.imdb_rating = vote_avg if vote_avg > 0 else existing.imdb_rating
        existing.poster_url = _poster_url(raw_item.get("poster_path"))
        existing.backdrop_url = _backdrop_url(raw_item.get("backdrop_path"))
        existing.tmdb_id = str(tmdb_id)
        existing.tags = genre_names
        existing.meta_info = meta_info
        existing.updated_at = datetime.utcnow()
        return False, existing

    title = Title(
        id=title_id,
        title=title_name,
        description=description,
        content_type=ContentTypeEnum.MOVIE if media_type == "movie" else ContentTypeEnum.SERIES,
        release_date=release_dt,
        runtime_minutes=120 if media_type == "movie" else 45,
        imdb_rating=vote_avg if vote_avg > 0 else None,
        pin_code=None,
        poster_url=_poster_url(raw_item.get("poster_path")),
        backdrop_url=_backdrop_url(raw_item.get("backdrop_path")),
        imdb_id=None,
        tmdb_id=str(tmdb_id),
        directors=[],
        writers=[],
        cast=[],
        tags=genre_names,
        meta_info=meta_info,
    )
    db.add(title)
    return True, title


def _discover_page(media_type: str, page: int, region: str) -> dict[str, Any]:
    endpoint = "/discover/movie" if media_type == "movie" else "/discover/tv"
    params = {
        "page": page,
        "sort_by": "popularity.desc",
        "watch_region": region,
        "with_watch_monetization_types": "flatrate|free|ads|rent|buy",
        "include_adult": "false",
        "vote_count.gte": 5,
        "with_original_language": "",
    }
    return _fetch_json(endpoint, params)


def ingest_tmdb_india_catalog(
    db: Session,
    *,
    pages_per_media_type: int,
    include_movies: bool,
    include_series: bool,
    region: str = DEFAULT_REGION,
) -> IngestionResult:
    pages = max(1, min(int(pages_per_media_type), 500))

    source_platform = _ensure_platform(db, "TMDB India Catalog")
    db.flush()

    inserted = 0
    updated = 0
    fetched = 0
    processed_pages = 0

    media_types: list[str] = []
    if include_movies:
        media_types.append("movie")
    if include_series:
        media_types.append("tv")

    if not media_types:
        raise TMDBIngestionError("At least one media type (movie or series) must be enabled")

    for media_type in media_types:
        genres_map = _genres_by_media_type(media_type)

        for page in range(1, pages + 1):
            payload = _discover_page(media_type, page, region)
            results = payload.get("results", [])
            if not results:
                break

            processed_pages += 1
            for item in results:
                fetched += 1
                was_inserted, title = _upsert_title(
                    db,
                    media_type="movie" if media_type == "movie" else "series",
                    raw_item=item,
                    genres_map=genres_map,
                    region=region,
                )
                if was_inserted:
                    inserted += 1
                else:
                    updated += 1

                mapping = db.query(TitlePlatformMap).filter(
                    TitlePlatformMap.title_id == title.id,
                    TitlePlatformMap.platform_id == source_platform.id,
                ).first()
                if not mapping:
                    db.add(
                        TitlePlatformMap(
                            id=str(uuid4()),
                            title_id=title.id,
                            platform_id=source_platform.id,
                            is_available=True,
                            available_from=datetime.utcnow(),
                        )
                    )

            db.commit()

    return IngestionResult(
        source="tmdb",
        region=region,
        pages_requested=pages,
        pages_processed=processed_pages,
        fetched_items=fetched,
        inserted_titles=inserted,
        updated_titles=updated,
    )


def _normalize_lang_code(value: str | None) -> str | None:
    if not value:
        return None
    code = value.strip().lower()
    return code if code else None


def _pick_tmdb_find_match(raw: dict[str, Any], content_type: ContentTypeEnum) -> dict[str, Any] | None:
    if content_type == ContentTypeEnum.SERIES:
        tv_hits = raw.get("tv_results") or []
        if tv_hits:
            return tv_hits[0]
        movie_hits = raw.get("movie_results") or []
        return movie_hits[0] if movie_hits else None

    movie_hits = raw.get("movie_results") or []
    if movie_hits:
        return movie_hits[0]
    tv_hits = raw.get("tv_results") or []
    return tv_hits[0] if tv_hits else None


def backfill_tmdb_original_language(
    db: Session,
    *,
    batch_size: int,
    only_missing: bool,
    dry_run: bool,
    max_retries: int,
    request_delay_ms: int,
) -> LanguageBackfillResult:
    """Backfill `meta_info.original_language` for existing titles via TMDB find API.

    Uses IMDb IDs that are already stored in the local `titles` table.
    """
    batch_size = max(1, min(int(batch_size), 25000))
    max_retries = max(0, min(int(max_retries), 6))
    request_delay_ms = max(0, min(int(request_delay_ms), 5000))

    query = db.query(Title).filter(Title.imdb_id.isnot(None))

    if only_missing:
        # Prioritize rows that are still missing original_language so each batch
        # advances enrichment coverage instead of re-scanning recently updated titles.
        query = query.filter(
            sa_text(
                "JSON_EXTRACT(meta_info, '$.original_language') IS NULL "
                "OR JSON_EXTRACT(meta_info, '$.original_language') IN ('', 'unknown')"
            )
        )
        query = query.order_by(Title.updated_at.asc().nullsfirst(), Title.id.asc())
    else:
        query = query.order_by(Title.updated_at.desc().nullslast(), Title.id.asc())

    rows = query.limit(batch_size).all()

    scanned = 0
    matched = 0
    updated = 0
    skipped = 0
    failed = 0

    for row in rows:
        scanned += 1
        meta = row.meta_info if isinstance(row.meta_info, dict) else {}

        existing_original = _normalize_lang_code(meta.get("original_language"))
        if only_missing and existing_original:
            skipped += 1
            continue

        imdb_id = (row.imdb_id or "").strip()
        if not imdb_id:
            skipped += 1
            continue

        payload: dict[str, Any] | None = None
        for attempt in range(max_retries + 1):
            try:
                payload = _fetch_json(
                    f"/find/{imdb_id}",
                    {"external_source": "imdb_id"},
                )
                break
            except TMDBIngestionError:
                if attempt >= max_retries:
                    failed += 1
                    payload = None
                    break
                # Exponential backoff keeps TMDB calls gentle and reduces transient failures.
                time.sleep(min(2**attempt, 5))

        if payload is None:
            continue

        hit = _pick_tmdb_find_match(payload, row.content_type)
        if not hit:
            skipped += 1
            continue

        matched += 1
        tmdb_lang = _normalize_lang_code(hit.get("original_language"))
        tmdb_id = hit.get("id")

        if not tmdb_lang:
            skipped += 1
            continue

        if existing_original == tmdb_lang:
            skipped += 1
            continue

        if dry_run:
            updated += 1
            continue

        language_codes = [
            str(code).strip().lower()
            for code in (meta.get("language_codes") or [])
            if str(code).strip()
        ]
        if tmdb_lang not in language_codes:
            language_codes.append(tmdb_lang)

        next_meta = {
            **meta,
            "original_language": tmdb_lang,
            "language_codes": sorted(set(language_codes)),
            "language_source": "tmdb_find",
            "language_backfilled_at": datetime.utcnow().isoformat() + "Z",
        }

        row.meta_info = next_meta
        if tmdb_id and not row.tmdb_id:
            row.tmdb_id = str(tmdb_id)
        row.updated_at = datetime.utcnow()
        updated += 1

        if request_delay_ms > 0:
            time.sleep(request_delay_ms / 1000.0)

    if not dry_run and updated > 0:
        db.commit()

    return LanguageBackfillResult(
        source="tmdb",
        scanned_titles=scanned,
        matched_titles=matched,
        updated_titles=updated,
        skipped_titles=skipped,
        failed_titles=failed,
    )
