from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.scrapers.manager import scraper_manager
from app.config import settings
from app.utils.logger import logger

scheduler = AsyncIOScheduler()

def start_scheduler():
    scheduler.add_job(
        scraper_manager.run_all, 
        'interval', 
        hours=settings.SCRAPE_INTERVAL_HOURS, 
        id="auto_scrape_job",
        name="Auto Scrape Fashion Deals"
    )
    scheduler.start()
    logger.info(f"⏰ Scheduler started. Running every {settings.SCRAPE_INTERVAL_HOURS} hours.")
