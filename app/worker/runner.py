from __future__ import annotations

import asyncio
import logging

from adapters.redis_queue import get_redis_client
from config import CONFIG
from core.models import ClipJob
from db.schema import init_db, update_job
from worker.pipeline import process

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def run_forever():
    init_db()
    redis = await get_redis_client()
    if redis is None:
        raise RuntimeError("REDIS_URL is required for worker")
    stream = CONFIG.get("redis_stream", "clip:queue")
    group = CONFIG.get("redis_group", "clip-workers")
    consumer = CONFIG.get("redis_consumer", "worker-1")
    try:
        await redis.xgroup_create(stream, group, id="0", mkstream=True)
    except Exception:
        pass
    while True:
        resp = await redis.xreadgroup(group, consumer, {stream: ">"}, count=1, block=5000)
        if not resp:
            continue
        for _, messages in resp:
            for msg_id, data in messages:
                job = ClipJob.from_redis_dict(data)
                try:
                    await process(job)
                    await redis.xack(stream, group, msg_id)
                except Exception as exc:
                    logger.exception("job failed: %s", job.id)
                    if job.attempts + 1 >= int(CONFIG.get("max_job_attempts", 3)):
                        update_job(job.id, status="dead", last_error=str(exc), attempts=job.attempts + 1)
                        await redis.xack(stream, group, msg_id)
                    else:
                        job.attempts += 1
                        await redis.xadd(stream, job.to_redis_dict())
                        await redis.xack(stream, group, msg_id)


if __name__ == "__main__":
    asyncio.run(run_forever())
