from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import init_db
from app.api.routes import router
from app.scheduler import start_scheduler
from app.utils.logger import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🟢 Initializing Database...")
    await init_db()
    logger.info("🟢 Starting Scheduler...")
    start_scheduler()
    yield
    logger.info("🔴 Shutting down...")

app = FastAPI(
    title="Fashion Deals Scraper API",
    description="Backend for scraping and serving fashion deals to mobile apps.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router, tags=["Deals"])

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
