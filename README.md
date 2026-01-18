# URL Shortener Microservices

A microservices-based URL shortener application built with FastAPI, Redis, and Redis Streams for event-driven architecture.

## Architecture

This project consists of three microservices:

1. **URL Service** - Handles URL shortening and redirection
2. **Analytics Service** - Tracks click analytics for shortened URLs
3. **API Gateway** - Single entry point that routes requests to appropriate services

### Communication Flow

```
Client → API Gateway → URL Service (for shortening/redirecting)
                   → Analytics Service (for analytics)

URL Service → Redis Stream → Analytics Service (event-driven analytics)
```

## Services

### 1. URL Service (Port 8001)

**Endpoints:**
- `POST /shorten` - Create a short URL
  - Request: `{"url": "https://example.com"}`
  - Response: `{"short_code": "abc123", "original_url": "https://example.com"}`
  
- `GET /{short_code}` - Get original URL (triggers analytics event)
  - Response: `{"original_url": "https://example.com"}`

**Environment Variables:**
- `REDIS_HOST` - Redis host (default: localhost)
- `REDIS_PORT` - Redis port (default: 6379)
- `REDIS_PASSWORD` - Redis password (optional)

### 2. Analytics Service (Port 8002)

**Endpoints:**
- `GET /analytics/{short_code}` - Get click analytics for a short code
  - Response: `{"short_code": "abc123", "clicks": 42}`

**Environment Variables:**
- `REDIS_HOST` - Redis host (default: localhost)
- `REDIS_PORT` - Redis port (default: 6379)
- `REDIS_PASSWORD` - Redis password (optional)

**Features:**
- Consumes click events from Redis Stream (`url_clicked`)
- Automatically starts consumer on service startup
- Tracks click counts per short code

### 3. API Gateway (Port 8000)

**Endpoints:**
- `POST /shorten` - Proxy to URL Service
- `GET /{short_code}` - Proxy to URL Service
- `GET /analytics/{short_code}` - Proxy to Analytics Service
- `GET /` - Health check

**Environment Variables:**
- `URL_SERVICE_URL` - URL Service endpoint (default: http://localhost:8001)
- `ANALYTICS_SERVICE_URL` - Analytics Service endpoint (default: http://localhost:8002)

## Setup & Installation

### Prerequisites

- Python 3.8+
- Redis server (local or remote)
- pip

### Installation Steps

1. **Clone the repository** (if applicable)

2. **Set up URL Service:**
   ```bash
   cd url-service
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your Redis credentials
   uvicorn main:app --port 8001
   ```

3. **Set up Analytics Service:**
   ```bash
   cd analytics-service
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your Redis credentials
   uvicorn main:app --port 8002
   ```

4. **Set up API Gateway:**
   ```bash
   cd api-gateway
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env if services run on different ports
   uvicorn main:app --port 8000
   ```

## Usage

### Creating a Short URL

```bash
curl -X POST "http://localhost:8000/shorten" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

### Accessing a Short URL

```bash
curl "http://localhost:8000/abc123"
```

### Getting Analytics

```bash
curl "http://localhost:8000/analytics/abc123"
```

## Project Structure

```
url-shortener-microservices/
├── api-gateway/
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── url-service/
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── analytics-service/
│   ├── main.py
│   ├── models.py
│   ├── consumer.py
│   ├── database.py
│   ├── requirements.txt
│   └── .env.example
└── README.md
```

## Technology Stack

- **FastAPI** - Modern Python web framework
- **Redis** - In-memory data store and message broker
- **Redis OM** - Object mapper for Redis
- **Redis Streams** - Event streaming for analytics
- **httpx** - Async HTTP client for API Gateway
- **Pydantic** - Data validation using Python type annotations

## Features

- ✅ URL shortening with random code generation
- ✅ Event-driven analytics using Redis Streams
- ✅ Real-time click tracking
- ✅ Microservices architecture with API Gateway
- ✅ Environment-based configuration
- ✅ Error handling and service discovery

## Troubleshooting

### Redis Connection Error

If you get an error like `Error 10061 connecting to localhost:6379`, Redis is not running or not accessible.

**Solution 1: Use Cloud Redis (Recommended)**

Create a `.env` file in both `url-service/` and `analytics-service/` directories:

```bash
# For url-service/.env and analytics-service/.env
REDIS_HOST=redis-12640.c212.ap-south-1-1.ec2.cloud.redislabs.com
REDIS_PORT=12640
REDIS_PASSWORD=your_redis_password_here
```

**Solution 2: Install Redis Locally (Windows)**

1. Download Redis for Windows from [Memurai](https://www.memurai.com/get-memurai) or use WSL2
2. Or use Docker:
   ```bash
   docker run -d -p 6379:6379 redis:latest
   ```

3. Start Redis and ensure it's running on port 6379

4. Create `.env` files with:
   ```bash
   REDIS_HOST=localhost
   REDIS_PORT=6379
   REDIS_PASSWORD=
   ```

**Verify Redis Connection:**

You can test the connection using:
```bash
python -c "import redis; r = redis.Redis(host='localhost', port=6379); print(r.ping())"
```

## Notes

- The analytics service uses Redis Streams for event-driven processing
- Click events are published to the `url_clicked` stream when URLs are accessed
- The analytics consumer runs in a background thread on service startup
- Short codes are 6 characters long by default (alphanumeric)
- Both `url-service` and `analytics-service` must use the **same Redis instance**

