"""Bootstrap TMDB catalog into the local database.

Usage:
    /usr/local/bin/python3 bootstrap_tmdb_catalog.py

Environment variables:
    TMDB_API_KEY
    TMDB_WATCH_REGION
    TMDB_BOOTSTRAP_PAGES_PER_MEDIA_TYPE
    TMDB_BOOTSTRAP_INCLUDE_MOVIES
    TMDB_BOOTSTRAP_INCLUDE_SERIES
"""

from __future__ import annotations

import os

from app.db.config import SessionLocal
from app.services.tmdb_ingestion_service import TMDBIngestionError, ingest_tmdb_india_catalog


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def main() -> int:
    db = SessionLocal()
    try:
        result = ingest_tmdb_india_catalog(
            db,
            pages_per_media_type=int(os.getenv("TMDB_BOOTSTRAP_PAGES_PER_MEDIA_TYPE", "300")),
            include_movies=_env_flag("TMDB_BOOTSTRAP_INCLUDE_MOVIES", True),
            include_series=_env_flag("TMDB_BOOTSTRAP_INCLUDE_SERIES", True),
            region=os.getenv("TMDB_WATCH_REGION", "IN").strip().upper() or "IN",
        )
        print(
            "TMDB bootstrap complete:",
            {
                "source": result.source,
                "region": result.region,
                "pages_requested": result.pages_requested,
                "pages_processed": result.pages_processed,
                "fetched_items": result.fetched_items,
                "inserted_titles": result.inserted_titles,
                "updated_titles": result.updated_titles,
            },
        )
        return 0
    except TMDBIngestionError as exc:
        print(f"TMDB bootstrap failed: {exc}")
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())