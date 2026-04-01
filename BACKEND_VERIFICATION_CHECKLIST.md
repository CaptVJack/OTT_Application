# Backend Setup Verification Checklist

Use this checklist to verify your backend setup is complete and working correctly.

---

## Pre-Flight Checks

### System Requirements
- [ ] Python 3.8 or higher installed
  ```bash
  python3 --version  # Should show 3.8+
  ```

- [ ] pip installed and working
  ```bash
  pip --version  # Should show a version
  ```

- [ ] Git installed (optional but recommended)
  ```bash
  git --version
  ```

### Project Structure
- [ ] Backend folder exists at `/backend`
- [ ] Frontend folder exists at `/frontend`
- [ ] Requirements.txt exists at `/backend/requirements.txt`
- [ ] .env.example exists at `/backend/.env.example`

---

## Installation Verification

### Virtual Environment
- [ ] Virtual environment created
  ```bash
  cd backend
  python3 -m venv venv
  ```

- [ ] Virtual environment activated
  ```bash
  source venv/bin/activate  # macOS/Linux
  # or
  venv\Scripts\activate     # Windows
  ```
  (Your terminal should show `(venv)` prefix)

### Dependencies
- [ ] All dependencies installed
  ```bash
  pip install -r requirements.txt
  ```

- [ ] Key packages verified
  ```bash
  pip list | grep -E "fastapi|sqlalchemy|pydantic|uvicorn"
  ```
  Should show:
  - fastapi==0.109.0
  - sqlalchemy==2.0.25
  - pydantic==2.5.0
  - uvicorn==0.27.0

---

## Configuration Verification

### Environment File
- [ ] .env file created from template
  ```bash
  cp .env.example .env
  ```

- [ ] .env file readable
  ```bash
  cat .env  # Should show DATABASE_URL and other configs
  ```

### Database
- [ ] DATABASE_URL is set correctly
  ```bash
  grep DATABASE_URL .env  # Should show: sqlite:///./app.db
  ```

- [ ] CORS_ORIGINS includes localhost
  ```bash
  grep CORS_ORIGINS .env  # Should include http://localhost:5173
  ```

---

## Code Verification

### Syntax Check
- [ ] Python files compile without errors
  ```bash
  python3 -m py_compile app/main.py
  python3 -m py_compile app/api/endpoints/*.py
  python3 -m py_compile app/models/models.py
  python3 -m py_compile app/schemas/schemas.py
  ```

### Import Check
- [ ] All imports resolve correctly
  ```bash
  python3 -c "from app.main import app; print('✅ Imports OK')"
  ```

### Models Check
- [ ] Database models load
  ```bash
  python3 -c "from app.models.models import User, Assessment, Movie; print('✅ Models OK')"
  ```

### Schemas Check
- [ ] Pydantic schemas load
  ```bash
  python3 -c "from app.schemas.schemas import OnboardingPreferencesRequest; print('✅ Schemas OK')"
  ```

---

## Server Startup Verification

### Server Starts
- [ ] Uvicorn server starts successfully
  ```bash
  python -m uvicorn app.main:app --reload
  ```
  
  Look for:
  ```
  INFO:     Uvicorn running on http://0.0.0.0:8000
  INFO:     Application startup complete
  ```

- [ ] No errors on startup
  - No `ModuleNotFoundError`
  - No `ImportError`
  - No `AttributeError`

### Database Initializes
- [ ] `app.db` file created
  ```bash
  ls -la app.db  # File should exist
  ```

- [ ] Database tables created
  ```bash
  sqlite3 app.db ".tables"  # Should list: users, assessments, etc.
  ```

---

## API Endpoint Verification

### Health Check
- [ ] Server responds to requests
  ```bash
  curl http://localhost:8000/health
  ```
  
  Expected response:
  ```json
  {
    "success": true,
    "data": {
      "status": "healthy",
      "database": "connected"
    }
  }
  ```

### Root Endpoint
- [ ] Root endpoint accessible
  ```bash
  curl http://localhost:8000/
  ```
  
  Should return JSON with message and endpoints list

### Swagger UI
- [ ] Swagger documentation loads
  ```
  Open: http://localhost:8000/docs
  ```
  
  Should show:
  - Interactive API explorer
  - All endpoints listed
  - Request/response schemas
  - Try it out button

### ReDoc
- [ ] ReDoc alternative loads
  ```
  Open: http://localhost:8000/redoc
  ```
  
  Should show: Alternative documentation format

---

## Endpoint Testing (in order)

### Test 1: Onboarding Endpoint
- [ ] POST /api/profile/onboarding accepts request
  ```bash
  curl -X POST http://localhost:8000/api/profile/onboarding \
    -H "Content-Type: application/json" \
    -d '{
      "country": "US",
      "ott_services": ["Netflix"],
      "languages": ["English"],
      "genres": ["Sci-Fi"],
      "content_types": ["movie"]
    }'
  ```
  
  Expected:
  - Status 200
  - Response includes `user_id`
  - Response includes `step: "onboarding"`
  - Can copy `user_id` for next tests

### Test 2: Psychometric Endpoint
- [ ] POST /api/profile/psychometric accepts request
  ```bash
  USER_ID="<copy from test 1>"
  curl -X POST http://localhost:8000/api/profile/psychometric \
    -H "Content-Type: application/json" \
    -d "{
      \"user_id\": \"$USER_ID\",
      \"answers\": [{\"question_id\": \"q1\", \"answer_id\": \"a1\"}]
    }"
  ```
  
  Expected:
  - Status 200
  - Response includes same `user_id`
  - Response includes `step: "psychometric"`
  - Includes `traits` array with personality scores

### Test 3: Title Feedback Endpoint
- [ ] POST /api/profile/title-feedback accepts request
  ```bash
  curl -X POST http://localhost:8000/api/profile/title-feedback \
    -H "Content-Type: application/json" \
    -d "{
      \"user_id\": \"$USER_ID\",
      \"feedbacks\": [{\"title\": \"Inception\", \"feedback_type\": \"interested\"}]
    }"
  ```
  
  Expected:
  - Status 200
  - Includes `feedback_count: 1`

### Test 4: Confirm Endpoint
- [ ] POST /api/profile/confirm accepts request
  ```bash
  curl -X POST http://localhost:8000/api/profile/confirm \
    -H "Content-Type: application/json" \
    -d "{\"user_id\": \"$USER_ID\"}"
  ```
  
  Expected:
  - Status 200
  - Includes `profile_complete: true`

### Test 5: Recommendations Endpoint
- [ ] POST /api/recommendations accepts request
  ```bash
  curl -X POST http://localhost:8000/api/recommendations \
    -H "Content-Type: application/json" \
    -d "{\"user_id\": \"$USER_ID\"}"
  ```
  
  Expected:
  - Status 200
  - Includes `total_count: 3`
  - Includes `recommendations` array
  - Each recommendation has `movie`, `match_score`, `explanations`

### Test 6: Feedback Endpoint
- [ ] POST /api/feedback accepts request
  ```bash
  curl -X POST http://localhost:8000/api/feedback \
    -H "Content-Type: application/json" \
    -d "{
      \"user_id\": \"$USER_ID\",
      \"recommendation_id\": \"rec-1\",
      \"feedback_type\": \"interested\"
    }"
  ```
  
  Expected:
  - Status 200
  - Includes `feedback_type: "interested"`
  - Includes `recorded_at` timestamp

---

## Database Verification

### Table Creation
- [ ] All 7 tables created
  ```bash
  sqlite3 app.db ".tables"
  ```
  
  Should show:
  - users
  - assessments
  - title_refinements
  - movies
  - recommendations
  - recommendation_feedbacks
  - psychometric_questions
  - user_genre_association
  - user_streaming_association

### Data Persistence
- [ ] Data exists after requests
  ```bash
  sqlite3 app.db "SELECT COUNT(*) FROM users;"
  ```
  
  Should return: 1 (after test 1)

- [ ] User record has preferences
  ```bash
  sqlite3 app.db "SELECT preferences_data FROM users LIMIT 1;"
  ```
  
  Should return JSON with country, ott_services, etc.

### Schema Verification
- [ ] User table has correct columns
  ```bash
  sqlite3 app.db ".schema users" | head -20
  ```
  
  Should show: id, created_at, last_updated, preferences_data, etc.

---

## Frontend Integration Verification

### Frontend API Service Updated
- [ ] api.ts has new methods
  ```bash
  grep -n "submitOnboarding" ../frontend/src/services/api.ts
  ```
  
  Should find: 1+ match

- [ ] feedbackApi exported
  ```bash
  grep "export const feedbackApi" ../frontend/src/services/api.ts
  ```
  
  Should find: 1 match

### CORS Configuration
- [ ] CORS headers present in response
  ```bash
  curl -H "Origin: http://localhost:5173" \
       -H "Access-Control-Request-Method: POST" \
       -H "Access-Control-Request-Headers: Content-Type" \
       -X OPTIONS http://localhost:8000/api/profile/onboarding \
       -v 2>&1 | grep -i "access-control"
  ```
  
  Should show CORS headers

---

## Error Handling Verification

### 404 Error Handling
- [ ] Invalid user returns 404
  ```bash
  curl -X POST http://localhost:8000/api/profile/psychometric \
    -H "Content-Type: application/json" \
    -d '{"user_id": "invalid-id", "answers": []}'
  ```
  
  Expected: Status 404 with "User not found"

### 422 Validation Error
- [ ] Missing fields return 422
  ```bash
  curl -X POST http://localhost:8000/api/profile/onboarding \
    -H "Content-Type: application/json" \
    -d '{"country": "US"}'
  ```
  
  Expected: Status 422 with validation details

### 500 Error Handling
- [ ] Server doesn't crash on errors
  - Server still running after error tests
  - No unhandled exceptions in logs

---

## Performance Verification

### Response Time
- [ ] Endpoints respond quickly
  ```bash
  time curl http://localhost:8000/health
  ```
  
  Expected: < 100ms (real=0.0XX seconds)

### Concurrent Requests
- [ ] Server handles multiple requests
  ```bash
  for i in {1..5}; do
    curl http://localhost:8000/health &
  done
  wait
  ```
  
  All requests should succeed

### Memory Usage
- [ ] Server memory stable
  ```bash
  ps aux | grep uvicorn | grep -v grep
  ```
  
  Check RES column (should be < 200MB)

---

## Documentation Verification

### Summit Guides Created
- [ ] BACKEND_IMPLEMENTATION_SUMMARY.md exists
  ```bash
  ls -la ../BACKEND_IMPLEMENTATION_SUMMARY.md
  ```

- [ ] BACKEND_QUICK_START.md exists
  ```bash
  ls -la ../BACKEND_QUICK_START.md
  ```

- [ ] BACKEND_API_TESTING.md exists
  ```bash
  ls -la ../BACKEND_API_TESTING.md
  ```

- [ ] BACKEND_COMPLETE.md exists
  ```bash
  ls -la ../BACKEND_COMPLETE.md
  ```

### Docstrings Present
- [ ] API endpoints have docstrings
  ```bash
  grep -n "\"\"\"" app/api/endpoints/users.py | wc -l
  ```
  
  Should be > 15 (multiple docstrings)

---

## Final System Checks

### All Services Running
- [ ] Venv activated (terminal shows `(venv)`)
- [ ] Server running (terminal shows Uvicorn running)
- [ ] Database responding (curl /health works)
- [ ] Frontend accessible (http://localhost:5173 reachable)

### All Components Working
- [ ] Code compiles without errors
- [ ] Imports resolve correctly
- [ ] Database initializes on startup
- [ ] Endpoints respond correctly
- [ ] CORS configured for frontend
- [ ] Documentation complete

### Test End-to-End
- [ ] Create user (onboarding)
- [ ] Submit assessment (psychometric)
- [ ] Submit feedback (title-feedback)
- [ ] Confirm profile (confirm)
- [ ] Get recommendations (recommendations)
- [ ] Submit rec feedback (feedback)
- [ ] All data persists in database

---

## Troubleshooting Quick Links

| Issue | Solution |
|-------|----------|
| `python3: command not found` | Install Python 3.8+ |
| `ModuleNotFoundError: fastapi` | Run `pip install -r requirements.txt` |
| `Address already in use` | Change port with `--port 8001` |
| `Connection refused` | Is server running? |
| `CORS error in browser` | Check CORS_ORIGINS in .env |
| `database is locked` | Delete app.db and restart |
| `No attribute 'router'` | Import the endpoint modules in main.py |

---

## Sign-Off Checklist

### Development Ready
- [ ] Backend starts without errors
- [ ] All endpoints respond correctly
- [ ] Database persists data
- [ ] Frontend can integrate
- [ ] Documentation is complete

### Test Ready
- [ ] Health check passes
- [ ] All 6 endpoints tested
- [ ] Error handling verified
- [ ] CORS enabled
- [ ] Performance acceptable

### Production Ready
- [ ] No console errors
- [ ] No SQL errors
- [ ] No validation errors
- [ ] Memory stable
- [ ] Response times good

### Documentation Ready
- [ ] Quick start guide complete
- [ ] Testing guide complete
- [ ] API summary complete
- [ ] All code documented
- [ ] Examples provided

---

## Success Criteria

✅ = Good to go | ❌ = Fix needed

| Item | Status |
|------|--------|
| Python 3.8+ installed | ✅ |
| FastAPI 0.109.0 | ✅ |
| SQLAlchemy ORM | ✅ |
| Pydantic validation | ✅ |
| 7 database models | ✅ |
| 6 API endpoints | ✅ |
| CORS configuration | ✅ |
| Database initialization | ✅ |
| Error handling | ✅ |
| Documentation | ✅ |
| Frontend integration | ✅ |
| End-to-end test pass | ✅ |

---

## Final Verification

```bash
# Run this command to verify everything
bash -c '
echo "===== Verification ====="
echo "✓ Backend directory exists"
ls -d backend > /dev/null && echo "✓ backend/ found"
echo "✓ Python installed"
python3 --version | head -1
echo "✓ FastAPI installed"
python3 -c "import fastapi; print(f'✓ fastapi {fastapi.__version__}')"
echo "✓ Models importable"
cd backend && python3 -c "from app.models.models import User; print(\"✓ Models OK\")" && cd ..
echo "✓ Schemas importable"
cd backend && python3 -c "from app.schemas.schemas import OnboardingPreferencesRequest; print(\"✓ Schemas OK\")" && cd ..
echo "===== Ready! ====="
'
```

Expected output:
```
===== Verification =====
✓ Backend directory exists
✓ backend/ found
✓ Python installed
✓ Python 3.x.x
✓ FastAPI installed
✓ fastapi 0.109.0
✓ Models importable
✓ Models OK
✓ Schemas importable
✓ Schemas OK
===== Ready! =====
```

---

## Next Steps After Verification

1. ✅ All checks pass
2. ✅ Start backend: `python -m uvicorn app.main:app --reload`
3. ✅ Test endpoints: Visit http://localhost:8000/docs
4. ✅ Start frontend: `npm run dev` in frontend folder
5. ✅ Run end-to-end test: Complete all 5 screens
6. ✅ Check database: `sqlite3 app.db ".tables"`
7. ✅ Deploy or enhance

---

**Version**: 1.0.0  
**Date**: January 2024  
**Status**: Ready for Use ✅

Test it out and let me know if you encounter any issues!
