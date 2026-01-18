from fastapi import FastAPI, HTTPException
from threading import Thread
from redis_om import NotFoundError
from models import URLAnalytics
from consumer import consume_events

app = FastAPI(title="Analytics Service")


@app.on_event("startup")
def start_consumer():
    thread = Thread(target=consume_events, daemon=True)
    thread.start()

@app.get("/analytics/{short_code}")
def get_analytics(short_code: str):
    try:
        analytics = URLAnalytics.get(short_code)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Analytics not found")

    return {
        "short_code": analytics.short_code,
        "clicks": analytics.clicks
    }
