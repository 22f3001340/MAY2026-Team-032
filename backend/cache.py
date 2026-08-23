import redis
import os

try:
    redis_client = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)
    redis_client.ping()
except Exception:
    import fakeredis
    redis_client = fakeredis.FakeRedis(decode_responses=True)
