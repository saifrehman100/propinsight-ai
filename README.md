# PropInsight AI

**AI-Powered Property Intelligence — US & Canada**

A production-ready real estate intelligence platform that aggregates property data from multiple sources and provides AI-powered insights using Google Gemini.

## Features

- **Multi-Country Support**: Search properties in both US and Canada with localized data sources
- **Property Data Aggregation**: Scrapes data from Zillow, Redfin, Realtor.ca, HouseSigma, and more
- **AI Property Chat**: Ask sophisticated questions about investment potential, pricing, condition, and more
- **Image Analysis**: AI-powered detection of property issues from photos
- **Price History & Comparables**: Track price changes and compare with similar properties
- **Investment Calculators**: Mortgage, ROI, and rental yield calculations
- **User Dashboard**: Save properties and track price changes over time

## Tech Stack

### Frontend
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS + shadcn/ui
- Zustand (state management)
- Firebase Auth
- Recharts, Leaflet, Framer Motion

### Backend
- FastAPI (Python 3.11+)
- Google Gemini 1.5 Pro
- BeautifulSoup + Playwright (web scraping)
- Firebase Firestore
- Redis (caching)

## Getting Started

### Prerequisites
- Node.js 18+
- Python 3.11+
- Docker & Docker Compose (optional)
- Firebase project
- Google Gemini API key

### Local Development

#### 1. Clone the repository
```bash
git clone https://github.com/yourusername/propinsight-ai.git
cd propinsight-ai
```

#### 2. Backend Setup

**⚠️ IMPORTANT: Install Playwright browsers for US scrapers to work!**

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# ⚠️ CRITICAL: Install Playwright browsers (required for US scrapers)
playwright install chromium
playwright install-deps

# Copy and configure environment variables
cp .env.example .env
# Edit .env with your API keys

# Run the backend
uvicorn app.main:app --reload
```

Backend will be available at http://localhost:8000

> **Troubleshooting US Scrapers:** If US property searches fail, see [`backend/SCRAPER_SETUP.md`](backend/SCRAPER_SETUP.md) for detailed troubleshooting.

#### 3. Frontend Setup
```bash
cd frontend
npm install

# Copy and configure environment variables
cp .env.example .env.local
# Edit .env.local with your configuration

# Run the frontend
npm run dev
```

Frontend will be available at http://localhost:3000

#### 4. Docker (Alternative)
```bash
# From project root
docker-compose up
```

## Environment Variables

### Backend (.env)
```env
# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true
ALLOWED_ORIGINS=http://localhost:3000

# Gemini AI
GEMINI_API_KEY=your_gemini_api_key

# Firebase
FIREBASE_PROJECT_ID=your_project_id
FIREBASE_PRIVATE_KEY=your_private_key
FIREBASE_CLIENT_EMAIL=your_client_email

# Redis
REDIS_URL=redis://localhost:6379

# Scraping
SCRAPER_TIMEOUT=30
SCRAPER_MAX_RETRIES=3
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_FIREBASE_API_KEY=your_api_key
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your_auth_domain
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your_project_id
NEXT_PUBLIC_GOOGLE_MAPS_KEY=your_maps_key
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

```
POST /api/v1/properties/search - Search for a property by address
GET  /api/v1/properties/{id} - Get property details
GET  /api/v1/properties/{id}/comparables - Get comparable properties
POST /api/v1/chat - Send message to AI
POST /api/v1/chat/analyze-images - Analyze property images
GET  /api/v1/users/saved - Get saved properties (auth required)
POST /api/v1/users/saved - Save a property (auth required)
```

## Project Structure

```
propinsight-ai/
├── frontend/          # Next.js frontend application
├── backend/           # FastAPI backend application
├── docker-compose.yml # Docker orchestration
└── README.md          # This file
```

See individual README files in `frontend/` and `backend/` for detailed documentation.

## Deployment

### Frontend (Vercel)
```bash
cd frontend
vercel deploy
```

### Backend (Google Cloud Run)
```bash
cd backend
gcloud run deploy propinsight-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Property data sourced from public listings on Zillow, Redfin, Realtor.ca, and other platforms
- AI powered by Google Gemini
- Built with ❤️ for real estate enthusiasts and investors

## Known Limitations

### Data Scraping
Real estate websites actively implement anti-scraping measures and frequently update their HTML structure. As a result:
- **Data freshness**: Live scraping may occasionally fail. The system automatically falls back to cached data (24-hour TTL)
- **Rate limiting**: Concurrent requests may be throttled by source websites
- **Regional variations**: Some scrapers work better in certain markets

### Recommended Solutions
For production deployments requiring guaranteed data reliability:
1. **Official APIs**: Consider using Zillow API, Realtor.com API, or RapidAPI real estate endpoints
2. **Manual entry**: Allow users to manually input property data as a fallback
3. **Hybrid approach**: Combine scraped data with manual updates

## Performance Optimization

### Caching Strategy
- Redis caches property data for 24 hours
- Stale data is automatically refreshed in the background
- Failed scrapes fallback to most recent cached data

### Scalability
- Async FastAPI backend handles concurrent requests efficiently
- Docker containerization enables horizontal scaling
- Redis session management supports distributed deployments

## Support

For issues and questions:
1. Check the API documentation at http://localhost:8000/docs
2. Review the project structure in frontend/backend README files
3. Open an issue on GitHub with:
   - Error messages from logs
   - Steps to reproduce
   - Environment details (OS, Python/Node version)