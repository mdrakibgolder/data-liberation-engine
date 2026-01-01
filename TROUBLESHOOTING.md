# 🔧 Data Liberation Engine - Troubleshooting Guide

## Quick Diagnostics

Run the health check first:
```powershell
.\check-health.ps1
```

## Common Issues & Solutions

### 🚫 Setup Issues

#### "Python not found"
**Problem**: Python is not installed or not in PATH

**Solution**:
1. Download Python from https://python.org (version 3.9+)
2. During installation, check "Add Python to PATH"
3. Restart PowerShell
4. Verify: `python --version`

#### "Node.js not found"
**Problem**: Node.js is not installed

**Solution**:
1. Download Node.js from https://nodejs.org (LTS version)
2. Install with default settings
3. Restart PowerShell
4. Verify: `node --version` and `npm --version`

#### "Execution policy error"
**Problem**: PowerShell script execution is disabled

**Solution**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 🗄️ Database Issues

#### "No such table: users"
**Problem**: Database not initialized

**Solution**:
```powershell
cd backend
python init_db.py
```

#### "Database is locked"
**Problem**: Multiple processes accessing SQLite

**Solution**:
1. Stop all backend servers (Ctrl+C)
2. Wait 5 seconds
3. Restart: `.\start.ps1`

#### "Corrupted database"
**Problem**: Database file is damaged

**Solution** (⚠️ This deletes all data):
```powershell
cd backend
rm data_liberation.db
python init_db.py
```

### 🔐 Authentication Issues

#### "Could not validate credentials"
**Problem**: JWT token expired or invalid

**Solution**:
1. Clear browser localStorage (F12 → Application → Local Storage)
2. Logout and login again

#### "Email already registered"
**Problem**: User already exists

**Solution**:
- Use a different email
- OR reset database (see above)
- OR login with existing credentials

#### "SECRET_KEY not set"
**Problem**: Environment variable missing

**Solution**:
```powershell
cd backend
# Generate a secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"
# Copy output and paste in .env file:
# SECRET_KEY=your-generated-key-here
```

### 🔌 Connection Issues

#### "Failed to fetch"
**Problem**: Backend not running or wrong URL

**Solution**:
1. Check backend is running on port 8000
2. Check `frontend\.env` has: `REACT_APP_API_URL=http://localhost:8000`
3. Restart frontend

#### "CORS error"
**Problem**: Cross-origin request blocked

**Solution**:
1. Check `backend\.env` has: `FRONTEND_URL=http://localhost:3000`
2. Restart backend
3. Clear browser cache

#### "Network Error"
**Problem**: Backend server not responding

**Solution**:
1. Check backend terminal for errors
2. Verify backend is running: visit http://localhost:8000
3. Check firewall isn't blocking port 8000

### 🔗 OAuth Issues

#### "Invalid redirect_uri"
**Problem**: OAuth redirect URI mismatch

**Solution**:
1. In platform's OAuth settings, set redirect URI to exactly:
   - Twitter: `http://localhost:8000/auth/twitter/callback`
   - Facebook: `http://localhost:8000/auth/facebook/callback`
   - Google: `http://localhost:8000/auth/google/callback`
2. Make sure no trailing slashes
3. Must be exact match (http vs https, localhost vs 127.0.0.1)

#### "Invalid client_id"
**Problem**: OAuth credentials wrong or missing

**Solution**:
1. Check `backend\.env` has correct credentials
2. Verify credentials in platform's developer console
3. Ensure no extra spaces in .env file

#### "OAuth state mismatch"
**Problem**: Security state parameter invalid

**Solution**:
1. Clear browser cookies
2. Try connecting again
3. Don't use browser "back" button during OAuth flow

### 📦 Dependency Issues

#### "Module not found" (Backend)
**Problem**: Python packages not installed

**Solution**:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

#### "Cannot find module" (Frontend)
**Problem**: Node modules not installed

**Solution**:
```powershell
cd frontend
npm install
```

#### "Version conflict"
**Problem**: Incompatible package versions

**Solution**:
```powershell
# Backend
cd backend
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt --upgrade

# Frontend
cd frontend
rm -r node_modules package-lock.json
npm install
```

### 🚀 Server Issues

#### "Port 8000 already in use"
**Problem**: Another process using backend port

**Solution**:
```powershell
# Find the process
netstat -ano | findstr :8000

# Kill it (replace PID with actual number)
taskkill /PID <PID> /F

# Or change backend port in main.py (last line):
# uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

#### "Port 3000 already in use"
**Problem**: Another process using frontend port

**Solution**:
```powershell
# Kill process on port 3000
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or change frontend port in vite.config.js:
# server: { port: 3001 }
```

#### "Backend crashes on start"
**Problem**: Error in Python code

**Solution**:
1. Read error message in terminal
2. Common causes:
   - Missing .env file → Copy from .env.example
   - Missing SECRET_KEY → Add to .env
   - Database error → Run init_db.py
   - Import error → Reinstall requirements.txt

#### "Frontend white screen"
**Problem**: JavaScript error in React

**Solution**:
1. Open browser console (F12)
2. Check for errors
3. Common causes:
   - API not responding → Start backend
   - Wrong API URL → Check .env
   - Build error → Delete node_modules, npm install

### 📊 Data Issues

#### "No data showing"
**Problem**: Data not fetched or normalized

**Solution**:
1. Connect platforms first (Platforms page)
2. Click "Fetch Data" for each platform
3. Go to Export page and click "Normalize Data"
4. Check Insights page

#### "Export fails"
**Problem**: Error during data export

**Solution**:
1. Check exports folder exists: `backend\exports`
2. Create if missing: `mkdir backend\exports`
3. Check write permissions
4. Try smaller export (less data)

#### "Charts not showing"
**Problem**: No data or chart library error

**Solution**:
1. Ensure data is normalized
2. Check browser console for errors
3. Verify recharts is installed: `cd frontend; npm list recharts`

### 🤖 AI Issues

#### "AI insights not working"
**Problem**: OpenAI API not configured

**Solution**:
1. Get API key from https://platform.openai.com/api-keys
2. Add to `backend\.env`:
   ```
   OPENAI_API_KEY=sk-...your-key-here
   ```
3. Restart backend

#### "OpenAI API error"
**Problem**: Invalid key or rate limit

**Solution**:
1. Verify API key is correct
2. Check OpenAI account has credits
3. Check rate limits on OpenAI dashboard
4. Try again later if rate limited

### 🔍 Debugging Tips

#### Enable Debug Mode

**Backend**:
```python
# In main.py, add:
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Frontend**:
```javascript
// In api.js, add:
api.interceptors.request.use((config) => {
  console.log('Request:', config);
  return config;
});
```

#### Check Logs

**Backend logs**: Look in terminal running uvicorn

**Frontend logs**: Browser console (F12 → Console tab)

**Network requests**: Browser DevTools (F12 → Network tab)

#### Test API Directly

Visit http://localhost:8000/docs to test endpoints interactively

### 🔄 Reset Everything

**Nuclear option** - start completely fresh:

```powershell
# Stop all servers (Ctrl+C in both terminals)

# Backend reset
cd backend
rm -r venv
rm data_liberation.db
rm -r __pycache__
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python init_db.py

# Frontend reset
cd ..\frontend
rm -r node_modules
rm package-lock.json
npm install

# Configure
cd ..
# Edit backend\.env with SECRET_KEY
# Edit frontend\.env if needed

# Start fresh
.\start.ps1
```

### 📱 Browser Issues

#### "LocalStorage errors"
**Problem**: Browser storage issues

**Solution**:
1. Open DevTools (F12)
2. Application → Local Storage
3. Delete all entries for localhost:3000
4. Refresh page

#### "CORS on localhost"
**Problem**: Browser security policy

**Solution**:
- Use http://localhost:3000 (not 127.0.0.1:3000)
- Don't mix http and https
- Ensure FRONTEND_URL matches exactly

#### "Cookies not working"
**Problem**: Cookie settings

**Solution**:
1. Check browser allows cookies
2. Make sure not in incognito mode
3. Clear site data in DevTools

### 🆘 Still Not Working?

1. **Run health check**:
   ```powershell
   .\check-health.ps1
   ```

2. **Check all requirements**:
   - Python 3.9+
   - Node.js 16+
   - Both servers running
   - .env files configured
   - Database initialized

3. **Look for error messages**:
   - Backend terminal
   - Frontend terminal
   - Browser console (F12)

4. **Try minimal setup**:
   - Fresh virtual environment
   - Fresh node_modules
   - New database
   - Default configuration

5. **Check documentation**:
   - README.md - Overview
   - SETUP.md - Setup steps
   - QUICK_REFERENCE.md - Commands
   - ARCHITECTURE.md - How it works

### 💡 Pro Tips

- Always run servers from project root using `.\start.ps1`
- Check both terminal windows for errors
- Use browser DevTools to debug frontend issues
- Read error messages carefully - they usually tell you what's wrong
- When in doubt, restart the servers
- Keep .env files up to date
- Backup your database before major changes

### 📞 Getting Help

If you're still stuck:
1. Check the error message carefully
2. Search for the error online
3. Check FastAPI/React documentation
4. Check platform API documentation (for OAuth issues)

### ✅ Prevention

**Best practices to avoid issues**:
- ✓ Keep dependencies updated
- ✓ Backup .env and database regularly
- ✓ Don't edit code while servers are running
- ✓ Use version control (git)
- ✓ Read error messages before asking for help
- ✓ Test after each change
- ✓ Keep SECRET_KEY secure
- ✓ Use environment variables for secrets

---

**Most issues can be solved by**:
1. Checking that both servers are running
2. Verifying .env files are configured
3. Ensuring database is initialized
4. Clearing browser cache/localStorage
5. Restarting the servers

Run `.\check-health.ps1` to diagnose issues automatically!
