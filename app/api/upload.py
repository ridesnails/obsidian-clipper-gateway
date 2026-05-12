from __future__ import annotations

from fastapi import APIRouter, Depends

from adapters.redis_queue import enqueue
from core.models import ClipJob, ClipResponse, UploadRequest
from db.schema import insert_job
from deps import verify_api_key

router = APIRouter(tags=["upload"])


@router.post("/upload-json", response_model=ClipResponse, status_code=202)
async def upload_json(req: UploadRequest, user=Depends(verify_api_key)):
    url = str(req.url or "https://local.upload/")
    job = ClipJob(url=url, html=req.html, title=req.title, tags=req.tags, options=req.dict(), user=user["name"], source=req.source)
    insert_job(job)
    await enqueue(job)
    return ClipResponse(job_id=job.id)
