from redis_om import HashModel
from database import redis


class User(HashModel):
    email: str
    password: str

    class Meta:
        database = redis