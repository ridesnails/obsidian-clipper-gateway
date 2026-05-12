import uvicorn

from web_clipper import app
from config import CONFIG
from db.schema import init_db
from api.clip import router as clip_router
from api.upload import router as upload_router
from api.health import router as health_router
from api.admin import router as admin_router
from api.telegram import router as telegram_router
from api.rss import router as rss_router
from api.mcp import router as mcp_router

# v2 routes are exposed both internally (/clip) and externally (/api/clip) so
# deployments with or without Traefik StripPrefix keep working.
for prefix in ("", "/api"):
    app.include_router(clip_router, prefix=prefix)
    app.include_router(upload_router, prefix=prefix)
    app.include_router(health_router, prefix=prefix)
    app.include_router(admin_router, prefix=prefix)
    app.include_router(mcp_router, prefix=prefix)

app.include_router(telegram_router)
app.include_router(rss_router)


@app.on_event("startup")
async def startup_v2_database():
    init_db()


if __name__ == "__main__":
    uvicorn.run(app, host=CONFIG.get("host", "0.0.0.0"), port=CONFIG.get("port", 8000))
