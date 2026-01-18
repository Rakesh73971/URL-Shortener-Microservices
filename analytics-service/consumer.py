from database import redis
from redis_om import NotFoundError
from models import URLAnalytics

STREAM_NAME = "url_clicked"
GROUP_NAME = "analytics_group"
CONSUMER_NAME = "analytics_1"


def create_group():
    try:
        redis.xgroup_create(
            name=STREAM_NAME,
            groupname=GROUP_NAME,
            id="0",
            mkstream=True
        )
        print("Consumer group created")
    except Exception:
        print("Consumer group already exists")


def consume_events():
    print("Analytics consumer started")
    create_group()

    while True:
        events = redis.xreadgroup(
            groupname=GROUP_NAME,
            consumername=CONSUMER_NAME,
            streams={STREAM_NAME: ">"},
            count=10,
            block=5000
        )

        if not events:
            continue

        for stream, messages in events:
            for message_id, data in messages:
                short_code = data["short_code"]

                try:
                    analytics = URLAnalytics.get(short_code)
                    analytics.clicks += 1
                except NotFoundError:
                    analytics = URLAnalytics(
                        pk=short_code,
                        short_code=short_code,
                        clicks=1
                    )

                analytics.save()

                # VERY IMPORTANT 👇
                redis.xack(STREAM_NAME, GROUP_NAME, message_id)
