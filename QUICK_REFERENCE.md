# 🚀 Data Liberation Engine - Quick Reference

## ⚡ Quick Start Commands

```powershell
# First time setup
.\setup.ps1

# Start the application
.\start.ps1

# Check if everything is configured
.\check-health.ps1
```

## 🌐 URLs

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | Main application |
| **Backend API** | http://localhost:8000 | REST API |
| **API Docs (Swagger)** | http://localhost:8000/docs | Interactive API documentation |
| **API Docs (ReDoc)** | http://localhost:8000/redoc | Alternative API docs |

## 📁 Important Files

| File | Purpose |
|------|---------|
| `backend\.env` | Backend configuration (SECRET_KEY, OAuth credentials) |
| `frontend\.env` | Frontend configuration (API URL) |
| `backend\data_liberation.db` | SQLite database file |
| `backend\exports\` | Exported data files |

## 🔑 Environment Variables (backend\.env)

### Required
```env
SECRET_KEY=your-random-secret-key-here  # MUST CHANGE THIS!
```

### Optional (for platform integrations)
```env
# Twitter
TWITTER_CLIENT_ID=your-twitter-client-id
TWITTER_CLIENT_SECRET=your-twitter-secret

# Facebook
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-secret

# Google (Fit, Drive)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-secret

# AI Features
OPENAI_API_KEY=your-openai-key
```

## 📡 Main API Endpoints

### Authentication
```
POST   /api/auth/register    - Register new user
POST   /api/auth/login       - Login (returns JWT token)
GET    /api/auth/me          - Get current user info
```

### Platforms
```
GET    /api/platforms                    - List available platforms
GET    /api/connections                  - Get user's connections
GET    /api/auth/{platform}/authorize    - Get OAuth URL
POST   /api/data/fetch/{platform}        - Fetch platform data
DELETE /api/connections/{id}             - Remove connection
```

### Data & Export
```
GET    /api/data/raw         - Get raw data
POST   /api/data/normalize   - Normalize data
POST   /api/export           - Export data (JSON/CSV/Excel)
```

### Insights
```
GET    /api/insights/summary      - Get statistics
POST   /api/insights/ai-analysis  - Generate AI insights
GET    /api/insights/charts       - Get chart data
```

## 🗂️ Project Structure

```
Data Liberation Engine/
├── backend/              # Python FastAPI
│   ├── main.py          # Main API
│   ├── models.py        # Database models
│   ├── services/        # Business logic
│   └── .env            # Configuration
│
├── frontend/            # React
│   ├── src/
│   │   ├── pages/      # Page components
│   │   └── components/ # Reusable components
│   └── .env           # Configuration
│
├── setup.ps1           # Setup script
├── start.ps1           # Start script
└── check-health.ps1    # Health check
```

## 🛠️ Common Tasks

### Reset Database
```powershell
cd backend
rm data_liberation.db
python init_db.py
```

### Install New Python Package
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install package-name
pip freeze > requirements.txt
```

### Install New Node Package
```powershell
cd frontend
npm install package-name
```

### Update Dependencies
```powershell
# Backend
cd backend
.\venv\Scripts\Activate.ps1
pip install --upgrade -r requirements.txt

# Frontend
cd frontend
npm update
```

## 🐛 Troubleshooting

### Backend won't start
```powershell
# Check Python is installed
python --version

# Reinstall dependencies
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Frontend won't start
```powershell
# Check Node.js is installed
node --version

# Reinstall dependencies
cd frontend
rm -r node_modules
npm install
```

### Port already in use
```powershell
# Find and kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or change port in backend/main.py (last line)
# and frontend/vite.config.js
```

### CORS errors
- Check `FRONTEND_URL` in `backend\.env` matches your frontend URL
- Ensure both servers are running

### OAuth not working
- Verify OAuth credentials in `backend\.env`
- Check redirect URIs match exactly in OAuth app settings
- Make sure you're using `http://localhost:8000/auth/{platform}/callback`

## 📊 Database Tables

| Table | Description |
|-------|-------------|
| `users` | User accounts |
| `platform_connections` | OAuth connections |
| `raw_data` | Original API responses |
| `normalized_data` | Processed data |
| `data_exports` | Export history |
| `ai_insights` | AI-generated insights |

## 🎨 Frontend Pages

| Route | Component | Purpose |
|-------|-----------|---------|
| `/` | Dashboard | Overview and stats |
| `/platforms` | Platforms | Manage connections |
| `/export` | DataExport | Export data |
| `/insights` | Insights | Analytics & charts |
| `/login` | Login | User login |
| `/register` | Register | New user signup |

## 📦 Key Dependencies

### Backend
- `fastapi` - Web framework
- `sqlalchemy` - Database ORM
- `pandas` - Data processing
- `openai` - AI insights
- `uvicorn` - ASGI server

### Frontend
- `react` - UI library
- `react-router-dom` - Routing
- `axios` - HTTP client
- `recharts` - Charts
- `tailwindcss` - Styling

## 🔐 Security Checklist

- [x] Change SECRET_KEY in .env
- [ ] Use HTTPS in production
- [ ] Enable environment-specific CORS
- [ ] Use PostgreSQL in production
- [ ] Encrypt OAuth tokens
- [ ] Regular security updates
- [ ] Rate limiting in production
- [ ] Input validation

## 📞 Getting Help

1. Check `SETUP.md` for detailed setup
2. Check `README.md` for overview
3. Check `FEATURES.md` for feature list
4. Check API docs at `/docs`
5. Check browser console for errors
6. Check backend terminal for API errors

## 🎯 Next Steps

1. ✅ Run `.\setup.ps1`
2. ✅ Edit `backend\.env` with SECRET_KEY
3. ✅ Run `.\start.ps1`
4. ✅ Visit http://localhost:3000
5. ✅ Create account and start liberating data!

## 💾 Backup Your Data

Important files to backup:
- `backend\.env` (credentials)
- `backend\data_liberation.db` (your data)
- `backend\exports\*` (exported files)

---

**Quick Help**: Run `.\check-health.ps1` to verify setup

**Documentation**: See `SETUP.md` for detailed instructions

**Features**: See `FEATURES.md` for complete feature list
