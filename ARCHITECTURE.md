# 🏗️ Data Liberation Engine - Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
│                    http://localhost:3000                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REACT FRONTEND (Vite)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Dashboard  │  │  Platforms   │  │   Insights   │          │
│  │     Page     │  │     Page     │  │     Page     │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                   │
│         └──────────────────┴──────────────────┘                   │
│                            │                                      │
│                   ┌────────▼────────┐                            │
│                   │  API Service    │                            │
│                   │  (Axios Client) │                            │
│                   └────────┬────────┘                            │
└────────────────────────────┼────────────────────────────────────┘
                             │ HTTP/REST
                             │ JWT Token
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FASTAPI BACKEND (Python)                        │
│                   http://localhost:8000                          │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    API ENDPOINTS                          │  │
│  │  /api/auth/*  /api/platforms  /api/data/*  /api/export   │  │
│  └───────────────────────┬──────────────────────────────────┘  │
│                          │                                       │
│  ┌───────────────────────▼──────────────────────────────────┐  │
│  │                 AUTHENTICATION LAYER                      │  │
│  │              JWT Token Validation & CORS                  │  │
│  └───────────────────────┬──────────────────────────────────┘  │
│                          │                                       │
│  ┌───────────────────────▼──────────────────────────────────┐  │
│  │                  BUSINESS LOGIC                           │  │
│  │  ┌────────────┐ ┌──────────────┐ ┌──────────────┐       │  │
│  │  │  Twitter   │ │   Facebook   │ │  Google Fit  │       │  │
│  │  │  Service   │ │   Service    │ │   Service    │       │  │
│  │  └────────────┘ └──────────────┘ └──────────────┘       │  │
│  │  ┌────────────┐ ┌──────────────┐ ┌──────────────┐       │  │
│  │  │    Data    │ │    Export    │ │      AI      │       │  │
│  │  │ Normalizer │ │   Service    │ │   Insights   │       │  │
│  │  └────────────┘ └──────────────┘ └──────────────┘       │  │
│  └───────────────────────┬──────────────────────────────────┘  │
│                          │                                       │
│  ┌───────────────────────▼──────────────────────────────────┐  │
│  │                    DATA LAYER                             │  │
│  │                  SQLAlchemy ORM                           │  │
│  └───────────────────────┬──────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   DATABASE (SQLite/PostgreSQL)                   │
│  ┌────────┐ ┌──────────────┐ ┌──────────┐ ┌────────────────┐  │
│  │ users  │ │ platform_    │ │ raw_data │ │ normalized_    │  │
│  │        │ │ connections  │ │          │ │ data           │  │
│  └────────┘ └──────────────┘ └──────────┘ └────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FILE SYSTEM                                 │
│  ┌────────────────────┐  ┌────────────────────┐                │
│  │  data_liberation.db│  │   exports/         │                │
│  │  (SQLite file)     │  │   - user_123.json  │                │
│  │                    │  │   - user_123.csv   │                │
│  └────────────────────┘  └────────────────────┘                │
└─────────────────────────────────────────────────────────────────┘
```

## External Integrations

```
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES                             │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Twitter API │  │ Facebook API │  │  Google API  │          │
│  │   (OAuth)    │  │   (OAuth)    │  │   (OAuth)    │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         │                  │                  │                   │
│         └──────────────────┴──────────────────┘                   │
│                            │                                      │
│                   OAuth 2.0 Flow                                 │
│                   Access Tokens                                  │
│                            │                                      │
└────────────────────────────┼────────────────────────────────────┘
                             │
                             ▼
                    Backend Services Layer

┌─────────────────────────────────────────────────────────────────┐
│                      OPENAI API (Optional)                       │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │             GPT-4 / GPT-3.5 Turbo                         │  │
│  │         AI-Powered Insights Generation                    │  │
│  └────────────────────────┬─────────────────────────────────┘  │
│                            │                                     │
└────────────────────────────┼─────────────────────────────────────┘
                             │
                             ▼
                     AI Insights Service
```

## Data Flow

### 1. User Authentication Flow
```
User → Login Form → Frontend
                     │
                     ▼
              POST /api/auth/login
                     │
                     ▼
           Backend Auth Service
                     │
          ┌──────────┴──────────┐
          ▼                     ▼
    Verify Password      Generate JWT
          │                     │
          └──────────┬──────────┘
                     ▼
              Return Token
                     │
                     ▼
         Frontend stores token
                     │
                     ▼
        Include in all requests
```

### 2. Platform Connection Flow
```
User → Connect Platform → Frontend
                            │
                            ▼
                  GET /api/auth/{platform}/authorize
                            │
                            ▼
                  Backend generates OAuth URL
                            │
                            ▼
              Redirect to Platform OAuth
                            │
                            ▼
                  User authorizes app
                            │
                            ▼
         Platform redirects to callback
                            │
                            ▼
              GET /api/auth/{platform}/callback
                            │
                            ▼
          Exchange code for access token
                            │
                            ▼
           Store token in database
```

### 3. Data Fetching Flow
```
User → Fetch Data → Frontend
                      │
                      ▼
            POST /api/data/fetch/{platform}
                      │
                      ▼
             Backend Service Layer
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
  Get stored token    Call Platform API
          │                       │
          └───────────┬───────────┘
                      ▼
              Receive raw data
                      │
                      ▼
           Store in raw_data table
                      │
                      ▼
              Return success
```

### 4. Data Normalization Flow
```
Raw Data (multiple platforms)
          │
          ▼
  Data Normalizer Service
          │
    ┌─────┴─────┐
    ▼           ▼
Twitter      Facebook
Normalizer   Normalizer   ...
    │           │
    └─────┬─────┘
          ▼
  Unified Data Format
          │
          ▼
normalized_data table
```

### 5. Export Flow
```
User → Export Request → Frontend
                          │
                          ▼
                 POST /api/export
                          │
                          ▼
                  Export Service
                          │
         ┌────────────────┼────────────────┐
         ▼                ▼                ▼
    to_json()       to_csv()        to_excel()
         │                │                │
         └────────────────┼────────────────┘
                          ▼
                 Write to file system
                          │
                          ▼
                  Return file path
```

## Component Architecture

### Backend Components
```
main.py (FastAPI App)
    │
    ├── Routers
    │   ├── /api/auth/*
    │   ├── /api/platforms
    │   ├── /api/data/*
    │   ├── /api/export
    │   └── /api/insights/*
    │
    ├── Dependencies
    │   ├── get_db() → Database session
    │   └── get_current_user() → User authentication
    │
    ├── Services
    │   ├── twitter_service.py
    │   ├── facebook_service.py
    │   ├── google_fit_service.py
    │   ├── data_normalizer.py
    │   ├── export_service.py
    │   └── ai_insights.py
    │
    └── Database
        ├── models.py → SQLAlchemy models
        ├── schemas.py → Pydantic schemas
        └── database.py → DB configuration
```

### Frontend Components
```
App.jsx (Main Component)
    │
    ├── AuthProvider (Context)
    │   └── User state management
    │
    ├── Router
    │   ├── Public Routes
    │   │   ├── /login → Login.jsx
    │   │   └── /register → Register.jsx
    │   │
    │   └── Private Routes (require auth)
    │       └── Layout.jsx
    │           ├── / → Dashboard.jsx
    │           ├── /platforms → Platforms.jsx
    │           ├── /export → DataExport.jsx
    │           └── /insights → Insights.jsx
    │
    └── Services
        └── api.js → API client
            ├── authService
            ├── platformService
            ├── dataService
            └── insightsService
```

## Security Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                           │
│                                                               │
│  1. HTTPS (Production)                                       │
│     └─ Encrypt all traffic                                  │
│                                                               │
│  2. CORS Protection                                          │
│     └─ Allow only specified origins                         │
│                                                               │
│  3. JWT Authentication                                       │
│     └─ Token-based auth, auto-expire                        │
│                                                               │
│  4. Password Hashing                                         │
│     └─ Bcrypt with salt                                     │
│                                                               │
│  5. OAuth 2.0                                                │
│     └─ Secure platform authentication                       │
│                                                               │
│  6. SQL Injection Prevention                                 │
│     └─ SQLAlchemy ORM, parameterized queries                │
│                                                               │
│  7. XSS Protection                                           │
│     └─ React auto-escaping, Content Security Policy         │
│                                                               │
│  8. Environment Variables                                    │
│     └─ Secrets stored in .env, not in code                  │
│                                                               │
│  9. Input Validation                                         │
│     └─ Pydantic schemas for request validation              │
│                                                               │
│  10. Rate Limiting (Ready)                                   │
│      └─ Configurable limits per endpoint                    │
└─────────────────────────────────────────────────────────────┘
```

## Deployment Architecture (Production)

```
┌──────────────────────────────────────────────────────────────┐
│                         USERS                                 │
└────────────────────────┬─────────────────────────────────────┘
                         │ HTTPS
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                    LOAD BALANCER / CDN                        │
│                 (Cloudflare, AWS CloudFront)                  │
└────────────┬──────────────────────────┬──────────────────────┘
             │                          │
             ▼                          ▼
┌─────────────────────┐    ┌──────────────────────┐
│  FRONTEND HOSTING   │    │  BACKEND HOSTING     │
│  (Vercel, Netlify)  │    │  (Railway, Heroku)   │
│   React Build       │    │   FastAPI App        │
└─────────────────────┘    └──────────┬───────────┘
                                      │
                                      ▼
                         ┌──────────────────────┐
                         │  DATABASE HOSTING    │
                         │  (AWS RDS, Heroku)   │
                         │   PostgreSQL         │
                         └──────────────────────┘
```

## Tech Stack Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      TECH STACK                              │
│                                                               │
│  Frontend                                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ React 18 + Vite + React Router + TailwindCSS         │  │
│  │ Axios + Recharts + Lucide Icons                      │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
│  Backend                                                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ FastAPI + Uvicorn + SQLAlchemy + Pydantic            │  │
│  │ Python-Jose + Passlib + Pandas + OpenAI              │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
│  Database                                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ SQLite (Development) / PostgreSQL (Production)       │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
│  External APIs                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Twitter API + Facebook Graph + Google Fit            │  │
│  │ OpenAI GPT-4                                         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

This architecture provides:
- ✅ Scalability
- ✅ Security
- ✅ Maintainability
- ✅ Extensibility
- ✅ Performance
- ✅ Privacy
