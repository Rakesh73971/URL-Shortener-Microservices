import os
from datetime import datetime
import random
import string
from pydantic import BaseModel, HttpUrl
from redis_om import get_redis_connection, HashModel, NotFoundError
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv

load_dotenv()

redis_config = {
    "host": os.getenv("REDIS_HOST", "localhost"),
    "port": int(os.getenv("REDIS_PORT", 6379)),
    "decode_responses": True
}

redis_password = os.getenv("REDIS_PASSWORD")
if redis_password:
    redis_config["password"] = redis_password

redis = get_redis_connection(**redis_config)



app = FastAPI(title="URL Service")

# --------------------
# Models
# --------------------
class URL(HashModel):
    short_code: str
    original_url: str
    created_at: str

    class Meta:
        database = redis


class URLCreate(BaseModel):
    url: HttpUrl


class URLResponse(BaseModel):
    short_code: str
    original_url: HttpUrl

def generate_short_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


@app.post("/shorten", response_model=URLResponse)
def create_short_url(data: URLCreate):
    short_code = generate_short_code()

    url = URL(
        pk=short_code,
        short_code=short_code,
        original_url=str(data.url),
        created_at=datetime.utcnow().isoformat()
    )
    url.save()

    return {
        "short_code": short_code,
        "original_url": data.url
    }


@app.get("/{short_code}")
def get_original_url(short_code: str):
    try:
        url = URL.get(short_code)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="URL not found")

    redis.xadd(
        "url_clicked",
        {
            "short_code": short_code,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

    return {"original_url": url.original_url}
