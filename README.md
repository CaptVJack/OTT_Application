# CinemaMatch - Full-Stack Movie Recommendation Application

A sophisticated content discovery and recommendation utility that uses AI-powered psychometric assessment to deliver personalized movie recommendations.

## 🎬 Overview

CinemaMatch guides users through an intelligent onboarding journey:
1. **Welcome** - Introduction and feature overview
2. **Psychometric Assessment** - Personality and preference questions
3. **Title Preference Refinement** - Rate sample titles to refine recommendations
4. **Review & Confirm** - Verify all settings before generating
5. **Recommendation Results** - Explore personalized picks with detailed explanations

## 🏗️ Architecture

### Frontend
- **React 18** + Vite for fast development
- **TypeScript** for type safety
- **Tailwind CSS** for responsive dark premium UI
- **Zustand** for lightweight state management
- **React Router** for client-side navigation
- **Axios** for API communication

### Backend
- **FastAPI** - Modern, fast Python web framework
- **SQLAlchemy** - ORM for database operations
- **SQLite** for MVP (PostgreSQL-ready architecture)
- **Pydantic** for data validation and API schemas

## 📁 Project Structure

```
OTT Application/
├── frontend/                 # React + Vite application
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/           # Page components (onboarding flow)
│   │   ├── services/        # API integration layer
│   │   ├── store/           # Zustand state management
│   │   ├── styles/          # Tailwind CSS and globals
│   │   ├── types/           # TypeScript definitions
│   │   ├── hooks/           # Custom React hooks
│   │   ├── utils/           # Helper functions
│   │   ├── router.tsx       # React Router configuration
│   │   ├── App.tsx          # Root component
│   │   └── main.tsx         # Entry point
│   ├── index.html           # HTML template
│   ├── vite.config.ts       # Vite configuration
│   ├── tailwind.config.js   # Tailwind CSS configuration
│   ├── tsconfig.json        # TypeScript configuration
│   └── package.json         # Dependencies
│
├── backend/                  # FastAPI application
│   ├── app/
│   │   ├── api/
│   │   │   ├── endpoints/   # API route handlers
│   │   │   │   ├── users.py         # User management
│   │   │   │   ├── assessment.py    # Psychometric assessment
│   │   │   │   ├── recommendations.py # Recommendations
│   │   │   │   ├── movies.py        # Movie search/details
│   │   │   │   └── health.py        # Health checks
│   │   │   └── __init__.py
│   │   ├── models/
│   │   │   └── models.py            # SQLAlchemy ORM models
│   │   ├── schemas/
│   │   │   └── schemas.py           # Pydantic request/response models
│   │   ├── services/
│   │   │   └── recommendation_service.py  # Recommendation logic
│   │   ├── db/
│   │   │   └── config.py            # Database configuration
│   │   ├── utils/                   # Helper functions
│   │   ├── main.py                  # FastAPI app initialization
│   │   └── __init__.py
│   ├── tests/                       # Test suite
│   ├── requirements.txt             # Python dependencies
│   ├── .env.example                 # Environment template
│   └── README.md
│
├── .github/
│   └── copilot-instructions.md      # VS Code Copilot configuration
│
└── README.md                        # This file
```

## 🚀 Quick Start

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Server runs at `http://localhost:5173`

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app.main:app --reload
```

API runs at `http://localhost:8000`
API Docs at `http://localhost:8000/docs`

## 🎨 Design System

### Dark Premium Entertainment Theme
- **Primary Accent**: Rose/Red (`#e11d48`)
- **Secondary Accent**: Purple (`#8b5cf6`)
- **Background**: Deep Navy (`#0f172a`)
- **Text**: Soft White (`#f1f5f9`)
- **Text Muted**: Slate Gray (`#cbd5e1`)

### Component Classes
- `.btn-primary` - Primary call-to-action buttons
- `.btn-secondary` - Secondary actions
- `.btn-ghost` - Tertiary/text buttons
- `.card` - Content containers
- `.card-hover` - Interactive cards
- `.gradient-text` - Gradient text effects
- `.section` - Page sections
- `.input` - Form inputs

## 🔄 Data Flow

### User Journey
1. Frontend loads and initializes Zustand store
2. User advances through onboarding steps
3. Assessment responses submitted to backend
4. Backend calculates genre affinities
5. Title refinements collected and stored
6. Recommendation engine generates personalized results
7. Frontend displays ranked recommendations with explanations

### API Integration
- Frontend proxy configured in `vite.config.ts` routes `/api/` to `http://localhost:8000`
- Axios instance in `services/api.ts` handles authentication and errors
- Type-safe request/response models from Pydantic schemas

## 📊 Database Schema

### Core Tables
- **users** - User profiles and preferences
- **assessments** - Psychometric assessment results
- **title_refinements** - User feedback on titles
- **movies** - Movie metadata cache
- **recommendations** - Generated recommendations
- **psychometric_questions** - Assessment question templates

### PostgreSQL Migration
To upgrade from SQLite to PostgreSQL:
1. Update `DATABASE_URL` in `.env`
2. Ensure PostgreSQL is running
3. Dependencies already support PostgreSQL via SQLAlchemy

## 🔧 Extension Points

### Adding New Endpoints
1. Create route handler in `backend/app/api/endpoints/`
2. Define Pydantic schema in `backend/app/schemas/schemas.py`
3. Add SQLAlchemy model if needed in `backend/app/models/models.py`
4. Include router in `backend/app/main.py`

### Adding New Pages
1. Create component in `frontend/src/pages/`
2. Add route in `frontend/src/router.tsx`
3. Update navigation in relevant components
4. Add Zustand actions if state needed

### Recommendation Algorithm
- Current: Mock implementation in `backend/app/services/recommendation_service.py`
- Future: Implement ML-based recommendation using:
  - Collaborative filtering
  - Content-based filtering
  - Hybrid approaches
  - Neural networks

## 🧪 Testing

### Frontend
```bash
npm run type-check  # Type checking
```

### Backend
```bash
# Tests to be implemented
pytest tests/
```

## 📝 Environment Variables

### Backend (.env)
```
DATABASE_URL=sqlite:///./app.db
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=["http://localhost:5173"]
```

### Frontend (optional)
```
VITE_API_URL=http://localhost:8000
```

## 🚀 Deployment

### Frontend
```bash
npm run build
# Deploy dist/ folder to any static hosting
```

### Backend
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
```

## 📚 Key Features

✅ **Responsive Design** - Works on mobile, tablet, desktop
✅ **Type Safety** - Full TypeScript + Python type hints
✅ **Form Validation** - Pydantic + client-side validation
✅ **State Management** - Zustand for minimal redux-like setup
✅ **API Service Layer** - Centralized API communication
✅ **Clean Architecture** - Modular, extensible structure
✅ **Dark Theme** - Premium entertainment-inspired UI
✅ **Explanation Cards** - Why recommendations are suggested
✅ **PostgreSQL Ready** - Easy migration path

## 🔐 Security Considerations

Future enhancements:
- JWT authentication
- Input validation and sanitization
- CORS configuration for production
- Rate limiting
- Password hashing for user accounts

## 📖 Documentation

- Frontend: See `frontend/README.md`
- Backend: See `backend/README.md`
- API Docs: `http://localhost:8000/docs` (Swagger UI)

## 🤝 Contributing

This is a starter template. Extend it by:
1. Implementing the recommendation algorithm
2. Integrating with movie API (TMDB, OMDB, etc.)
3. Adding user authentication
4. Building the community/sharing features
5. Implementing analytics

## 📄 License

This project is open source and available under the MIT License.

## 🎯 Next Steps

1. **Install dependencies** for both frontend and backend
2. **Run both servers** (frontend on 5173, backend on 8000)
3. **Test the onboarding flow** in browser
4. **Review the code** to understand the architecture
5. **Customize** the theme, components, and recommendation logic

---

**Version:** 0.1.0  
**Last Updated:** March 2026
