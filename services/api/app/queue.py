import os

from redis import Redis

QUEUE_NAME = os.getenv("QUEUE_NAME", "applyflow:autoapply")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")


def get_redis() -> Redis:
    return Redis.from_url(REDIS_URL, decode_responses=True)


def enqueue_application_id(application_id: int) -> None:
    client = get_redis()
    client.rpush(QUEUE_NAME, str(application_id))
