from redis_om import HashModel
from database import redis

class URLAnalytics(HashModel):
    short_code: str
    clicks: int = 0

    class Meta:
        database = redis