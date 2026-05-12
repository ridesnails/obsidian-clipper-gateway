from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from db.schema import get_job, list_dead_jobs
from deps import verify_api_key

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/jobs/{job_id}")
async def job_detail(job_id: str, _=Depends(verify_api_key)):
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return job


@router.get("/dlq")
async def dlq(_=Depends(verify_api_key)):
    return {"jobs": list_dead_jobs()}
