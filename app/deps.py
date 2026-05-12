from __future__ import annotations

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from config import CONFIG

security = HTTPBearer(auto_error=True)


async def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    if credentials.credentials != CONFIG.get("api_key"):
        raise HTTPException(status_code=401, detail="Invalid authentication token", headers={"WWW-Authenticate": "Bearer"})
    return {"name": "api"}


async def get_redis():
    from adapters.redis_queue import get_redis_client
    return await get_redis_client()
