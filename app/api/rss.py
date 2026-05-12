from fastapi import APIRouter, Depends
from api.clip import clip_url
from core.models import ClipRequest
from deps import verify_api_key

router = APIRouter(tags=["rss"])


@router.post("/webhook/rss")
async def rss_webhook(req: ClipRequest, user=Depends(verify_api_key)):
    req.source = "rss"
    return await clip_url(req, user)
