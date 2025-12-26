# PropInsight AI - Backend

FastAPI backend for the PropInsight AI real estate intelligence platform.

## Features

- **Multi-source web scraping** for US and Canada properties
- **Google Gemini AI** integration for chat and image analysis
- **Firebase Firestore** for data persistence
- **Redis caching** for performance optimization
- **RESTful API** with comprehensive endpoints
- **Production-ready** with error handling, logging, and validation

## Tech Stack

- FastAPI 0.104+
- Python 3.11+
- Google Gemini 1.5 Pro
- Firebase Admin SDK
- Redis
- BeautifulSoup4 & Playwright (web scraping)
- Pydantic (validation)

## Project Structure

```
backend/
├── app/
│   ├── api/              # API endpoints
│   ├── models/           # Pydantic models
│   ├── schemas/          # Request/response schemas
│   ├── services/         # Business logic
│   ├── scrapers/         # Web scrapers (US/Canada)
│   ├── llm/              # Gemini AI integration
│   ├── db/               # Database clients
│   ├── utils/            # Utility functions
│   ├── config/           # Configuration
│   └── main.py           # FastAPI application
├── tests/                # Test suite
├── scripts/              # Utility scripts
├── requirements.txt      # Python dependencies
└── Dockerfile           # Docker configuration
```

## Setup

### Prerequisites

- Python 3.11+
- Redis server (or Upstash Redis URL)
- Firebase project credentials
- Google Gemini API key

### Installation

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Playwright browsers:
```bash
playwright install chromium
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

### Required Environment Variables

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

## Running the Server

### Development
```bash
uvicorn app.main:app --reload
```

### Production
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker
```bash
docker build -t propinsight-backend .
docker run -p 8000:8000 --env-file .env propinsight-backend
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Properties
```
POST   /api/v1/properties/search          - Search for property
GET    /api/v1/properties/{id}            - Get property details
GET    /api/v1/properties/{id}/comparables - Get comparable properties
POST   /api/v1/properties/{id}/analyze    - Run AI analysis
```

#### Chat
```
POST   /api/v1/chat                       - Send chat message
POST   /api/v1/chat/analyze-images        - Analyze property images
GET    /api/v1/chat/history/{property_id} - Get chat history
```

#### Users (Authentication Required)
```
GET    /api/v1/users/me                   - Get current user
GET    /api/v1/users/saved                - Get saved properties
POST   /api/v1/users/saved                - Save property
DELETE /api/v1/users/saved/{id}           - Remove saved property
GET    /api/v1/users/searches             - Get search history
```

## Testing

Run tests:
```bash
pytest
```

With coverage:
```bash
pytest --cov=app --cov-report=html
```

## Web Scrapers

The platform supports multiple data sources:

### US Sources
- **Zillow** (primary) - Property listings, Zestimate, price history
- **Redfin** - Listings and estimates
- **Realtor.com** - MLS listings

### Canada Sources
- **Realtor.ca** (primary) - MLS listings
- **HouseSigma** - Sold data, estimates (Ontario)
- **Zolo.ca** - Listings and neighborhood data

All scrapers:
- Implement retry logic with exponential backoff
- Handle rate limiting and anti-bot measures
- Normalize data to unified schema
- Cache results to reduce requests

## AI Features

### Gemini Chat
- Contextual property analysis
- Investment advice and calculations
- Market insights
- Price analysis vs comparables

### Gemini Vision
- Property image analysis
- Defect detection (cracks, water damage, etc.)
- Condition assessment
- Renovation recommendations

## Deployment

### Google Cloud Run

1. Build and push to Container Registry:
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/propinsight-backend
```

2. Deploy to Cloud Run:
```bash
gcloud run deploy propinsight-api \
  --image gcr.io/PROJECT_ID/propinsight-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY
```

### AWS/Azure
See deployment guides in the main README.

## Contributing

1. Follow PEP 8 style guide
2. Add type hints to all functions
3. Write docstrings for public APIs
4. Add tests for new features
5. Run `black` and `isort` before committing

## License

MIT License - see LICENSE file
