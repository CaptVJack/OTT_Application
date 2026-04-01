"""
Main FastAPI Application Initialization

Configures the FastAPI app with:
- CORS settings for frontend integration
- Database initialization
- API route registration
- Middleware setup
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="CinemaMatch - Movie Recommendation API",
    description="AI-powered personalized movie recommendation engine with 5-step onboarding",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS Configuration for React frontend on different port
cors_origins = os.getenv("CORS_ORIGINS", '["http://localhost:5173", "http://localhost:3000"]')
try:
    origins = json.loads(cors_origins)
except:
    origins = ["http://localhost:5173", "http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and register API routers
# NOTE: Vite proxy strips the /api prefix before forwarding to this server,
# so routes must NOT include /api prefix here.
try:
    from app.api.endpoints import recommendations as recommendations_endpoints
    from app.api.endpoints import auth as auth_endpoints
    from app.api.endpoints import users as users_endpoints
    from app.api.endpoints import assessment as assessment_endpoints
    from app.api.endpoints import feedback as feedback_endpoints
    from app.api.endpoints import movies as movies_endpoints
    app.include_router(auth_endpoints.router)                     # → /auth/...
    app.include_router(recommendations_endpoints.router)          # → /recommendations/...
    app.include_router(users_endpoints.router, prefix="/users")   # → /users/profile/...
    app.include_router(assessment_endpoints.router)               # → /assessment/...
    app.include_router(feedback_endpoints.router)                 # → /feedback/...
    app.include_router(movies_endpoints.router)                   # → /movies/...
except Exception as e:
    print(f"Warning: Could not load API routers: {e}")


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _bootstrap_tmdb_catalog_if_enabled() -> None:
    if not _env_flag("AUTO_INGEST_TMDB_ON_STARTUP", False):
        return

    from app.db.config import SessionLocal
    from app.models.models import Title
    from app.services.tmdb_ingestion_service import TMDBIngestionError, ingest_tmdb_india_catalog

    db = SessionLocal()
    try:
        existing_titles = db.query(Title).count()
        skip_if_populated = _env_flag("TMDB_BOOTSTRAP_SKIP_IF_DATA_EXISTS", True)
        if existing_titles > 0 and skip_if_populated:
            print(f"TMDB bootstrap skipped: dataset already contains {existing_titles} titles")
            return

        pages_per_media_type = int(os.getenv("TMDB_BOOTSTRAP_PAGES_PER_MEDIA_TYPE", "300"))
        include_movies = _env_flag("TMDB_BOOTSTRAP_INCLUDE_MOVIES", True)
        include_series = _env_flag("TMDB_BOOTSTRAP_INCLUDE_SERIES", True)
        region = os.getenv("TMDB_WATCH_REGION", "IN").strip().upper() or "IN"

        result = ingest_tmdb_india_catalog(
            db,
            pages_per_media_type=pages_per_media_type,
            include_movies=include_movies,
            include_series=include_series,
            region=region,
        )
        print(
            "TMDB bootstrap complete: "
            f"fetched={result.fetched_items} inserted={result.inserted_titles} updated={result.updated_titles}"
        )
    except TMDBIngestionError as exc:
        print(f"TMDB bootstrap skipped: {exc}")
    except Exception as exc:
        print(f"TMDB bootstrap failed: {exc}")
    finally:
        db.close()


def _bootstrap_imdb_catalog_if_enabled() -> None:
    if not _env_flag("AUTO_INGEST_IMDB_ON_STARTUP", False):
        return

    from app.db.config import SessionLocal
    from app.models.models import Title
    from app.services.imdb_ingestion_service import ImdbIngestionError, ingest_imdb_catalog

    db = SessionLocal()
    try:
        existing_titles = db.query(Title).count()
        skip_if_populated = _env_flag("IMDB_BOOTSTRAP_SKIP_IF_DATA_EXISTS", True)
        if existing_titles > 0 and skip_if_populated:
            print(f"IMDb bootstrap skipped: dataset already contains {existing_titles} titles")
            return

        result = ingest_imdb_catalog(
            db,
            max_titles=int(os.getenv("IMDB_BOOTSTRAP_MAX_TITLES", "50000")),
            min_votes=int(os.getenv("IMDB_BOOTSTRAP_MIN_VOTES", "25")),
            include_movies=_env_flag("IMDB_BOOTSTRAP_INCLUDE_MOVIES", True),
            include_series=_env_flag("IMDB_BOOTSTRAP_INCLUDE_SERIES", True),
            start_year_from=int(os.getenv("IMDB_BOOTSTRAP_START_YEAR_FROM", "1950")),
        )
        print(
            "IMDb bootstrap complete: "
            f"fetched={result.fetched_titles} inserted={result.inserted_titles} updated={result.updated_titles}"
        )
    except ImdbIngestionError as exc:
        print(f"IMDb bootstrap failed: {exc}")
    except Exception as exc:
        print(f"IMDb bootstrap failed: {exc}")
    finally:
        db.close()

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    import app.models.models  # register all ORM models with Base
    from app.db.config import init_db
    init_db()
    _bootstrap_imdb_catalog_if_enabled()
    _bootstrap_tmdb_catalog_if_enabled()

# Health check endpoint (minimal, no dependencies)
@app.get("/health", tags=["Health"])
async def health_check():
    """Simple health check endpoint"""
    return {
        "status": "healthy",
        "service": "CinemaMatch API",
        "version": "1.0.0"
    }

# API root endpoint
@app.get("/", tags=["Root"])
async def root():
    """API root endpoint with service information"""
    return {
        "service": "CinemaMatch - Movie Recommendation API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "message": "Welcome to CinemaMatch! Use /docs for API documentation."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

