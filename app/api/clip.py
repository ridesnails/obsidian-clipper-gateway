from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from adapters.redis_queue import enqueue
from core.models import ClipJob, ClipRequest, ClipResponse
from db.schema import insert_job
from deps import verify_api_key

router = APIRouter(tags=["clip"])


@router.post("/clip", response_model=ClipResponse, status_code=202)
async def clip_url(req: ClipRequest, user=Depends(verify_api_key)):
    job = ClipJob(url=str(req.url), tags=req.tags, options=req.dict(), user=user["name"], source=req.source)
    insert_job(job)
    try:
        await enqueue(job)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Queue unavailable: {exc}") from exc
    return ClipResponse(job_id=job.id)
