import os
from redis_om import get_redis_connection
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
