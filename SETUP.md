# Setup Instructions for Data Liberation Engine

Follow these steps to set up and run the Data Liberation Engine on your Windows machine.

## Prerequisites

Before starting, ensure you have:
- Python 3.9 or higher
- Node.js 16 or higher
- npm or yarn package manager

## Step-by-Step Setup

### 1. Backend Setup

Open PowerShell and navigate to the backend directory:

```powershell
cd "d:\My Folder\Data Liberation Engine\backend"
```

Create and activate a Python virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the example environment file:

```powershell
cp .env.example .env
```

Edit the `.env` file and set at minimum:
- `SECRET_KEY` (generate a random string)
- Add OAuth credentials for platforms you want to support

Example to generate a secret key:
```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. Initialize the Database

```powershell
python init_db.py
```

### 4. Frontend Setup

Open a new PowerShell window and navigate to the frontend directory:

```powershell
cd "d:\My Folder\Data Liberation Engine\frontend"
```

Install Node.js dependencies:

```powershell
npm install
```

Copy the frontend environment file:

```powershell
cp .env.example .env
```

### 5. Running the Application

You need two terminal windows running simultaneously.

**Terminal 1 - Backend:**
```powershell
cd "d:\My Folder\Data Liberation Engine\backend"
.\venv\Scripts\Activate.ps1
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd "d:\My Folder\Data Liberation Engine\frontend"
npm start
```

### 6. Access the Application

Open your browser and navigate to:
```
http://localhost:3000
```

The backend API will be available at:
```
http://localhost:8000
```

API documentation (Swagger):
```
http://localhost:8000/docs
```

## Getting OAuth Credentials

### Twitter (X)
1. Go to https://developer.twitter.com/
2. Create a new app in the Developer Portal
3. Enable OAuth 2.0
4. Set redirect URI to `http://localhost:8000/auth/twitter/callback`
5. Copy Client ID and Client Secret to your `.env` file

### Facebook
1. Go to https://developers.facebook.com/
2. Create a new app
3. Add Facebook Login product
4. Set redirect URI to `http://localhost:8000/auth/facebook/callback`
5. Copy App ID and App Secret to your `.env` file

### Google (for Google Fit)
1. Go to https://console.cloud.google.com/
2. Create a new project
3. Enable Google Fit API
4. Create OAuth 2.0 credentials
5. Set redirect URI to `http://localhost:8000/auth/google/callback`
6. Copy Client ID and Client Secret to your `.env` file

## Optional: AI Insights

To enable AI-powered insights:

1. Get an OpenAI API key from https://platform.openai.com/
2. Add to your backend `.env` file:
```
OPENAI_API_KEY=your-api-key-here
```

## Troubleshooting

### Port Already in Use
If port 3000 or 8000 is already in use, you can change them:

Backend (edit `main.py` last line):
```python
uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

Frontend (edit `vite.config.js`):
```javascript
server: {
  port: 3001,
  ...
}
```

### CORS Issues
Make sure the backend `.env` has:
```
FRONTEND_URL=http://localhost:3000
```

### Database Issues
To reset the database:
```powershell
cd backend
rm data_liberation.db
python init_db.py
```

## Next Steps

1. Register a new account at http://localhost:3000/register
2. Login with your credentials
3. Navigate to "Platforms" to connect your accounts
4. Fetch data from connected platforms
5. Go to "Export Data" to normalize and download your data
6. Check "Insights" for visualizations and AI analysis

## Support

For issues:
- Check the browser console for frontend errors
- Check the backend terminal for API errors
- Ensure all environment variables are set correctly
- Verify OAuth redirect URIs match exactly

Happy data liberation! 🎉
