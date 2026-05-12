from fastapi import APIRouter

router = APIRouter(tags=["mcp"])


@router.get("/mcp")
async def mcp_info():
    return {"service": "clipper-gateway", "tools": ["clip_url", "search_clippings", "get_job_status"]}
