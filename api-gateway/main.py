import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from dotenv import load_dotenv
import httpx

load_dotenv()

app = FastAPI(title="URL Shortener API Gateway")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

URL_SERVICE_URL = os.getenv("URL_SERVICE_URL", "http://localhost:8001")
ANALYTICS_SERVICE_URL = os.getenv("ANALYTICS_SERVICE_URL", "http://localhost:8002")


class URLCreate(BaseModel):
    url: HttpUrl


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "URL Shortener API Gateway",
        "services": {
            "url_service": URL_SERVICE_URL,
            "analytics_service": ANALYTICS_SERVICE_URL
        }
    }


@app.post("/shorten")
async def shorten_url(data: URLCreate):
    """Create a short URL"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{URL_SERVICE_URL}/shorten",
                json={"url": str(data.url)},
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"URL service error: {e.response.text}"
            )
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Unable to connect to URL service: {str(e)}"
            )


@app.get("/analytics/{short_code}")
async def get_analytics(short_code: str):
    """Get analytics for a short URL"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{ANALYTICS_SERVICE_URL}/analytics/{short_code}",
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"Analytics service error: {e.response.text}"
            )
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Unable to connect to analytics service: {str(e)}"
            )


@app.get("/{short_code}")
async def redirect_url(short_code: str):
    """Get original URL and redirect"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{URL_SERVICE_URL}/{short_code}",
                timeout=10.0
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"URL service error: {e.response.text}"
            )
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Unable to connect to URL service: {str(e)}"
            )