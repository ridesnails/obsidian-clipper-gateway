from __future__ import annotations

from config import CONFIG

_client = None


async def get_redis_client():
    global _client
    if _client is not None:
        return _client
    url = CONFIG.get("redis_url")
    if not url:
        return None
    import redis.asyncio as redis
    _client = redis.from_url(url, decode_responses=False)
    return _client


async def enqueue(job) -> None:
    redis = await get_redis_client()
    if redis is not None:
        await redis.xadd(CONFIG.get("redis_stream", "clip:queue"), job.to_redis_dict())
