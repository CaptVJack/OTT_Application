"""Bootstrap IMDb catalog into the local database.

Usage:
    /usr/local/bin/python3 bootstrap_imdb_catalog.py
"""

from __future__ import annotations

import os

from app.db.config import SessionLocal
from app.services.imdb_ingestion_service import ImdbIngestionError, ingest_imdb_catalog


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def main() -> int:
    db = SessionLocal()
    try:
        result = ingest_imdb_catalog(
            db,
            max_titles=int(os.getenv("IMDB_BOOTSTRAP_MAX_TITLES", "50000")),
            min_votes=int(os.getenv("IMDB_BOOTSTRAP_MIN_VOTES", "25")),
            include_movies=_env_flag("IMDB_BOOTSTRAP_INCLUDE_MOVIES", True),
            include_series=_env_flag("IMDB_BOOTSTRAP_INCLUDE_SERIES", True),
            start_year_from=int(os.getenv("IMDB_BOOTSTRAP_START_YEAR_FROM", "1950")),
        )
        print(
            "IMDb bootstrap complete:",
            {
                "source": result.source,
                "fetched_titles": result.fetched_titles,
                "inserted_titles": result.inserted_titles,
                "updated_titles": result.updated_titles,
                "language_enriched_titles": result.language_enriched_titles,
            },
        )
        return 0
    except ImdbIngestionError as exc:
        print(f"IMDb bootstrap failed: {exc}")
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
