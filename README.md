# Data Liberation Engine

A comprehensive tool to export, consolidate, and analyze your personal data from multiple platforms.

## Features

- 🔐 **OAuth Integration**: Secure login to multiple platforms
- 📥 **Data Export**: Download personal data in JSON/CSV formats
- 🔄 **Data Normalization**: Merge and standardize data across platforms
- 📊 **Visualizations**: Interactive charts and summaries
- 🤖 **AI Insights**: Smart analytics and pattern detection
- 🔒 **Privacy-First**: All data stored locally, you own your data

## Supported Platforms

- Social Media: Twitter, Facebook, Instagram, LinkedIn
- Fitness: Google Fit, Fitbit, Apple Health
- Finance: Plaid-supported banks
- Cloud Storage: Google Drive, Dropbox
- More platforms can be added via the plugin system

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **OAuth2**: Secure authentication
- **Pandas**: Data processing and normalization
- **OpenAI API**: AI-powered insights (optional)

### Frontend
- **React.js**: User interface
- **Recharts**: Data visualization
- **Axios**: API communication
- **TailwindCSS**: Styling

### Database
- **SQLite**: Default (lightweight, portable)
- **PostgreSQL**: Production option

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- npm or yarn

### Installation

1. **Clone and navigate to the project**
```bash
cd "d:\My Folder\Data Liberation Engine"
```

2. **Set up the backend**
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

3. **Set up the frontend**
```bash
cd ../frontend
npm install
```

4. **Configure environment variables**
```bash
# Copy example env files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
# Edit .env files with your API keys
```

5. **Initialize the database**
```bash
cd backend
python init_db.py
```

6. **Run the application**

Terminal 1 - Backend:
```bash
cd backend
uvicorn main:app --reload --port 8000
```

Terminal 2 - Frontend:
```bash
cd frontend
npm start
```

7. **Access the app**
Open http://localhost:3000 in your browser

## Configuration

### Backend Environment Variables (.env)
```env
DATABASE_URL=sqlite:///./data_liberation.db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OAuth Credentials
TWITTER_CLIENT_ID=your-twitter-client-id
TWITTER_CLIENT_SECRET=your-twitter-secret
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-secret
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-secret

# Optional: AI Features
OPENAI_API_KEY=your-openai-key
```

### Getting OAuth Credentials

#### Twitter
1. Go to https://developer.twitter.com/
2. Create an app
3. Get Client ID and Secret

#### Facebook
1. Go to https://developers.facebook.com/
2. Create an app
3. Get App ID and Secret

#### Google
1. Go to https://console.cloud.google.com/
2. Create OAuth 2.0 credentials
3. Get Client ID and Secret

## Usage

1. **Connect Platforms**: Click "Add Platform" and authenticate with OAuth
2. **Fetch Data**: Select platforms and click "Download Data"
3. **View Insights**: Navigate to the dashboard for visualizations
4. **Export Data**: Download consolidated data in JSON or CSV format
5. **AI Analysis**: Enable AI insights for pattern detection and recommendations

## Project Structure

```
Data Liberation Engine/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── models.py               # Database models
│   ├── schemas.py              # Pydantic schemas
│   ├── database.py             # Database configuration
│   ├── auth.py                 # OAuth and authentication
│   ├── services/               # Platform integrations
│   │   ├── twitter_service.py
│   │   ├── facebook_service.py
│   │   ├── google_fit_service.py
│   │   └── ...
│   ├── utils/
│   │   ├── data_normalizer.py  # Data normalization
│   │   ├── export.py           # Export utilities
│   │   └── ai_insights.py      # AI analytics
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── pages/              # Page components
│   │   ├── services/           # API services
│   │   └── App.js
│   ├── public/
│   └── package.json
└── README.md
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Security Notes

- All OAuth tokens are encrypted before storage
- Data is stored locally on your machine
- No data is shared with third parties
- Regular security audits recommended
- Use environment variables for sensitive data

## Roadmap

- [ ] Support for more platforms
- [ ] Advanced AI insights
- [ ] Data encryption at rest
- [ ] Mobile app
- [ ] Plugin system for custom integrations
- [ ] Automated data refresh
- [ ] Data comparison across time periods

## Contributing

Contributions welcome! Please read CONTRIBUTING.md first.

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [Create an issue]
- Documentation: [Wiki]

## Privacy Policy

This tool is designed with privacy in mind:
- All data processing happens locally
- You control what data is fetched
- You can delete all data at any time
- No telemetry or tracking

---

Built with ❤️ for data privacy and ownership
