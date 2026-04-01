<!-- VS Code Copilot Customization Instructions -->

# CinemaMatch - Full-Stack Movie Recommendation Application

## Project Overview

This workspace contains a complete full-stack movie recommendation application with:

### Frontend (React + Vite)
- TypeScript with strong typing
- React Router for navigation
- Zustand for state management
- Tailwind CSS for dark premium theme
- Comprehensive API service layer

### Backend (FastAPI + Python)
- FastAPI with automatic OpenAPI docs
- SQLAlchemy ORM (SQLite MVP, PostgreSQL-ready)
- Pydantic for validation
- Clean modular architecture

## Project Structure

```
├── frontend/              # React Vite application
│   ├── src/
│   │   ├── components/   # Reusable UI components
│   │   ├── pages/        # Onboarding journey pages
│   │   ├── services/     # API integration layer
│   │   ├── store/        # Zustand state store
│   │   ├── types/        # TypeScript types
│   │   ├── styles/       # Tailwind CSS
│   │   └── router.tsx    # React Router setup
│   └── vite.config.ts    # Vite + Tailwind config
│
└── backend/              # FastAPI application
    ├── app/
    │   ├── api/
    │   │   └── endpoints/ # API route handlers
    │   ├── models/        # SQLAlchemy ORM
    │   ├── schemas/       # Pydantic validation
    │   ├── services/      # Business logic
    │   └── db/            # Database config
    ├── requirements.txt   # Python dependencies
    └── .env.example       # Configuration template
```

## Expected Folder Contents

### After Setup
- `frontend/node_modules/` - Node dependencies (auto-created)
- `backend/venv/` - Python virtual environment (created separately)
- Both packages have their own dependency management
- No shared node_modules or venv between frontend and backend

## Development Workflow

### Starting Development
1. **Frontend**: `cd frontend && npm install && npm run dev`
2. **Backend**: `cd backend && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt && python -m uvicorn app.main:app --reload`

### Key Files to Know
- Frontend entry: `frontend/src/main.tsx`
- Backend entry: `backend/app/main.py`
- Frontend routes: `frontend/src/router.tsx`
- API endpoints: `backend/app/api/endpoints/`
- Shared types: Both use `types/index.ts` (frontend) and schemas (backend)

## Architecture Highlights

### Frontend
- **Components**: Reusable, typed React components
- **Pages**: 5-step onboarding flow (Welcome → Psychometric → Preferences → Review → Results)
- **Store**: Zustand for lightweight state management
- **API**: Axios with centralized service layer
- **Styling**: Tailwind CSS with dark premium entertainment theme

### Backend
- **API Structure**: Modular endpoints (users, assessment, recommendations, movies, health)
- **Database**: SQLAlchemy ORM with SQLite (PostgreSQL ready)
- **Validation**: Pydantic schemas for all requests/responses
- **Extensibility**: Service layer for business logic (recommendation engine)

## Key Technologies

| Layer | Technology | Version |
|-------|-----------|---------|
| Frontend | React | 18.2.0 |
| Frontend | Vite | 5.0.0 |
| Frontend | TypeScript | 5.3.0 |
| Frontend | Tailwind CSS | 3.4.0 |
| Frontend | Zustand | 4.4.0 |
| Frontend | React Router | 6.22.0 |
| Backend | FastAPI | 0.109.0 |
| Backend | SQLAlchemy | 2.0.25 |
| Backend | Pydantic | 2.5.0 |
| Database | SQLite | (MVP) |

## Environment Configuration

### Backend .env
```
DATABASE_URL=sqlite:///./app.db
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=["http://localhost:5173"]
```

### Frontend (Vite proxy)
- Configured in `vite.config.ts`
- Routes `/api` to `http://localhost:8000`

## API Documentation

When backend is running:
- API Docs: `http://localhost:8000/docs` (Swagger UI)
- ReDoc: `http://localhost:8000/redoc`
- Health: `http://localhost:8000/health`

## Common Tasks

### Adding a New Frontend Page
1. Create component in `frontend/src/pages/`
2. Add route in `frontend/src/router.tsx`
3. Update store if needed in `frontend/src/store/`

### Adding a New API Endpoint
1. Create route handler in `backend/app/api/endpoints/`
2. Define schema in `backend/app/schemas/schemas.py`
3. Add ORM model if needed in `backend/app/models/models.py`
4. Include router in `backend/app/main.py`

### Using the Recommendation Store
```typescript
import { useRecommendationStore } from '@/store/recommendationStore';

const { onboarding, goToStep, completeStep } = useRecommendationStore();
```

### Making API Calls
```typescript
import { userApi, assessmentApi, recommendationApi } from '@/services/api';

const profile = await userApi.getProfile(userId);
```

## Codebase Standards

### TypeScript
- Strong typing required
- No implicit `any` types
- Use union types for flexibility
- Interfaces for API contracts

### Python
- Type hints on all functions
- Docstrings for modules and functions
- Pydantic for data validation
- Service layer for business logic

### CSS/Styling
- Tailwind CSS first
- Custom classes in `globals.css`
- Mobile-first responsive design
- Dark premium entertainment theme

## Performance Optimization

### Frontend
- Vite for fast builds
- Code splitting via React Router
- CSS purging with Tailwind
- Lazy loading for images

### Backend
- SQLAlchemy connection pooling
- Pydantic validation caching
- Response compression (FastAPI default)
- Database indexing (for PostgreSQL)

## Testing Strategy

### Frontend
- Type checking: `npm run type-check`
- Manual testing via browser
- Component testing framework: TBD

### Backend
- API testing via Swagger UI
- Unit tests: `pytest tests/`
- Database testing with fixtures

## Debugging Tips

### Frontend
- React DevTools extension
- Network tab for API calls
- Zustand DevTools available
- Check browser console for errors

### Backend
- FastAPI `/docs` Swagger UI
- Check terminal for uvicorn logs
- Use `print()` or logging for debugging
- Database browser: sqlite-browser (optional)

## Migration Path

### SQLite → PostgreSQL
1. Update `DATABASE_URL` in `.env`
2. Modify connection args in `backend/app/db/config.py`
3. Recreate database or use Alembic migrations
4. No code changes needed (SQLAlchemy abstraction)

## Known Limitations (MVP)

- Mock recommendation algorithm (no real ML yet)
- No user authentication
- No persistent user sessions
- SQLite single-file database
- No real movie data (mock data only)

## Next Steps for Production

1. Integrate real movie API (TMDB, OMDB)
2. Implement recommendation ML algorithm
3. Add user authentication (JWT/OAuth)
4. Migrate to PostgreSQL
5. Add comprehensive logging
6. Implement caching (Redis)
7. Add API rate limiting
8. Deploy (Vercel for frontend, Heroku/AWS for backend)

## Support & Documentation

- Frontend README: `frontend/README.md`
- Backend README: `backend/README.md`
- Root README: `README.md`
- API Docs: `http://localhost:8000/docs`

---

**Version:** 0.1.0  
**Last Updated:** March 2026  
**Status:** MVP Complete - Ready for extension
