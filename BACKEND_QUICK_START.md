# Backend Quick Start Guide

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual environment support (venv or virtualenv)

## Installation Steps

### 1. Set Up Python Virtual Environment

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables

```bash
cp .env.example .env
```

No changes needed for local development (defaults work fine).

### 4. Initialize Database

The database initializes automatically on server startup. If you want to reset it:

```bash
rm app.db  # Delete existing database file
# Database will be recreated on next startup
```

## Running the Server

### Option A: Development Mode (with hot reload)

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started server process [12345]
INFO:     Application startup complete
```

### Option B: Production Mode

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Option C: Using the included script

```bash
python main.py
```

## Testing the API

### Check Server Health

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "database": "connected",
    "timestamp": "2024-01-15T12:00:00Z"
  }
}
```

### Test Onboarding Endpoint

```bash
curl -X POST http://localhost:8000/api/profile/onboarding \
  -H "Content-Type: application/json" \
  -d '{
    "country": "US",
    "ott_services": ["Netflix", "Prime Video"],
    "languages": ["English"],
    "genres": ["Sci-Fi", "Thriller"],
    "content_types": ["movie", "series"]
  }'
```

Expected response:
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "step": "onboarding",
  "message": "Preferences saved successfully"
}
```

### Interactive API Testing

1. Open **Swagger UI**: http://localhost:8000/docs
   - Test all endpoints directly
   - See request/response examples
   - Automated validation

2. Open **ReDoc** (alternative docs): http://localhost:8000/redoc

## API Endpoints Quick Reference

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/profile/onboarding` | Screen 1: Save preferences |
| POST | `/api/profile/psychometric` | Screen 2: Save assessment |
| POST | `/api/profile/title-feedback` | Screen 3: Save feedback |
| POST | `/api/profile/confirm` | Screen 4: Confirm profile |
| POST | `/api/recommendations` | Screen 5: Generate recs |
| POST | `/api/feedback` | Submit rec feedback |
| GET | `/health` | Health check |

## Troubleshooting

### Port Already in Use

If port 8000 is in use, change it:

```bash
python -m uvicorn app.main:app --reload --port 8001
```

### Module Not Found Error

```bash
# Ensure venv is activated
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Database Lock Error

```bash
# Delete corrupted database
rm app.db
# Will be recreated on next startup
```

### CORS Issues with Frontend

Check `CORS_ORIGINS` in `.env`:
```
CORS_ORIGINS=["http://localhost:5173", "http://localhost:3000"]
```

If using a different port, add it to the list.

## Database Location

- **SQLite database**: `backend/app.db`
- View with: `sqlite3 app.db ".schema"`

## File Uploads/Logs

- No file uploads implemented in MVP
- Logs go to console (add file logging in production)

## Next Steps

1. ✅ **Frontend Integration**: Test with React app on http://localhost:5173
2. **Test All Flows**: Use Swagger UI at http://localhost:8000/docs
3. **Database**: Inspect `app.db` after running some endpoints
4. **Backend Development**: Modify `app/api/endpoints/` to add features

## Development Tips

### Auto-reload Not Working?

Check if using Windows and try:
```bash
pip install watchfiles
```

### Want to See Database Content?

```bash
sqlite3 app.db
sqlite> SELECT * FROM users;
sqlite> .tables  # See all tables
```

### Debugging Request/Response

Use Python logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Performance Notes

**Current Setup**:
- Single-threaded development: 1 worker
- All requests synchronous
- SQLite for MVP (fine for <100 users)

**For Production**:
- Use PostgreSQL
- Increase workers (4-8)
- Add Redis caching
- Use async endpoints

## Stopping the Server

Press `Ctrl+C` in the terminal running the server.

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | sqlite:///./app.db | Database connection string |
| API_HOST | 0.0.0.0 | Server host |
| API_PORT | 8000 | Server port |
| CORS_ORIGINS | ["http://localhost:5173", ...] | Allowed frontend origins |

## Common Development Workflow

```bash
# 1. Start server in one terminal
python -m uvicorn app.main:app --reload

# 2. In another terminal, test endpoints
curl http://localhost:8000/health

# 3. View docs in browser
# http://localhost:8000/docs

# 4. Make code changes
# Uvicorn auto-reloads on file save

# 5. When done, deactivate venv
deactivate
```

## Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **SQLAlchemy Docs**: https://docs.sqlalchemy.org/
- **Pydantic Docs**: https://docs.pydantic.dev/
- **Uvicorn Docs**: https://www.uvicorn.org/

---

**Version**: 1.0.0  
**Last Updated**: January 2024
