from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.config import get_settings
from app.services.cache import cache_service
from app.routers.market import router as market_router
from app.routers.alerts import router as alerts_router
from app.db.session import engine
from app.db.models import Base
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.scheduler import check_alerts
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse



settings = get_settings()
scheduler = AsyncIOScheduler()

async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await cache_service.connect()
    await create_tables()
    scheduler.add_job(check_alerts, "interval", minutes=1, id="check_alerts")
    scheduler.start()
    print("Scheduler başlatıldı")
    yield
    scheduler.shutdown()
    await cache_service.close()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

app.include_router(market_router)
app.include_router(alerts_router)

@app.get("/health")
async def health():
    return {"status": "ok", "app": settings.app_name}

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
async def root():
    return FileResponse("app/static/index.html")
