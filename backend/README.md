# Backend API Server

Python FastAPI application for the movie recommendation engine.

## Project Structure

```
app/
├── api/
│   ├── endpoints/     # API route handlers
│   └── __init__.py
├── models/            # SQLAlchemy ORM models
├── schemas/           # Pydantic request/response models
├── services/          # Business logic
├── db/                # Database configuration and initialization
├── utils/             # Helper functions
└── main.py           # FastAPI app initialization
tests/                 # Test suite
requirements.txt       # Python dependencies
.env.example          # Environment variables template
```

## Installation

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Running the Server

```bash
uvicorn app.main:app --reload
```

Server runs at `http://localhost:8000`

API docs at `http://localhost:8000/docs`

## Online Dataset Ingestion (TMDB, India-ready)

To move away from hardcoded content and ingest a large real catalog:

1. Set `TMDB_API_KEY` in `.env` (copy from `.env.example`)
2. Run backend
3. Trigger ingestion:

```bash
curl -X POST http://localhost:8000/movies/ingest/tmdb \
	-H "Content-Type: application/json" \
	-d '{
		"pages_per_media_type": 300,
		"include_movies": true,
		"include_series": true,
		"region": "IN"
	}'
```

Notes:
- Each page has up to 20 titles.
- `300` pages for movie + `300` pages for TV can ingest up to ~12,000 entries.
- Region `IN` ensures the dataset is scoped to India-accessible catalog rules from TMDB discover APIs.

Check dataset size:

```bash
curl http://localhost:8000/movies/dataset/stats
```

Recommendation endpoint automatically uses DB-ingested titles first and falls back to hardcoded catalog only when DB is empty.

## Automatic Bootstrap Options

If you want the dataset to load automatically when the backend starts, set these in `.env`:

```bash
AUTO_INGEST_TMDB_ON_STARTUP=true
TMDB_BOOTSTRAP_PAGES_PER_MEDIA_TYPE=300
TMDB_BOOTSTRAP_INCLUDE_MOVIES=true
TMDB_BOOTSTRAP_INCLUDE_SERIES=true
TMDB_BOOTSTRAP_SKIP_IF_DATA_EXISTS=true
TMDB_WATCH_REGION=IN
```

This lets the backend populate the database on startup as long as `TMDB_API_KEY` is present.

You can also bootstrap without calling the API by running:

```bash
cd backend
/usr/local/bin/python3 bootstrap_tmdb_catalog.py
```

## IMDb Dataset Ingestion (No API Key)

If TMDB access is blocked, you can build a large dataset from IMDb public non-commercial files.

Trigger via API:

```bash
curl -X POST http://localhost:8000/movies/ingest/imdb \
	-H "Content-Type: application/json" \
	-d '{
		"max_titles": 50000,
		"min_votes": 25,
		"include_movies": true,
		"include_series": true,
		"start_year_from": 1950
	}'
```

Or run CLI bootstrap:

```bash
cd backend
/usr/local/bin/python3 bootstrap_imdb_catalog.py
```

Optional startup auto-ingest:

```bash
AUTO_INGEST_IMDB_ON_STARTUP=true
IMDB_BOOTSTRAP_MAX_TITLES=50000
IMDB_BOOTSTRAP_MIN_VOTES=25
IMDB_BOOTSTRAP_INCLUDE_MOVIES=true
IMDB_BOOTSTRAP_INCLUDE_SERIES=true
IMDB_BOOTSTRAP_START_YEAR_FROM=1950
IMDB_BOOTSTRAP_SKIP_IF_DATA_EXISTS=true
IMDB_ALLOW_INSECURE_SSL=false
```

If IMDb ingestion fails with SSL certificate verification errors on your machine, install dependencies from `requirements.txt` (includes `certifi`). As a temporary last resort, set `IMDB_ALLOW_INSECURE_SSL=true`.

Periodic refresh workflow:

```bash
cd backend
bash scripts/refresh_imdb_catalog.sh
```

Optional refresh tuning via environment variables:

```bash
IMDB_REFRESH_MAX_TITLES=50000
IMDB_REFRESH_MIN_VOTES=5
IMDB_REFRESH_START_YEAR_FROM=1930
IMDB_REFRESH_INCLUDE_MOVIES=true
IMDB_REFRESH_INCLUDE_SERIES=true
IMDB_API_BASE_URL=http://localhost:8000
```

Sample cron entry (every day at 3 AM):

```bash
0 3 * * * cd /Users/vjacob849@apac.comcast.com/OTT\ Application/backend && /bin/bash scripts/refresh_imdb_catalog.sh >> /tmp/imdb_refresh.log 2>&1
```

## Database

Uses SQLite for MVP. To upgrade to PostgreSQL later:
1. Update `SQLALCHEMY_DATABASE_URL` in `app/db/config.py`
2. Run migrations with Alembic
3. Update connection string in `.env`
