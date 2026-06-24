from typing import List
from app.scrapers.base import BaseScraper
from app.scrapers.site_dynamic import DynamicSiteScraper
from app.scrapers.site_static import StaticSiteScraper
from app.utils.logger import logger

class ScraperManager:
    def __init__(self):
        self.scrapers: List[BaseScraper] = [
            DynamicSiteScraper(),
            StaticSiteScraper()
        ]

    async def run_all(self):
        logger.info("🚀 Starting scraping job...")
        total_saved = 0
        
        for scraper in self.scrapers:
            try:
                raw_deals = await scraper.scrape()
                saved = await scraper.save_deals(raw_deals)
                total_saved += saved
            except Exception as e:
                logger.error(f"❌ Scraper {scraper.name} failed completely: {e}")
                
        logger.info(f"✅ Scraping job finished. Total new deals saved: {total_saved}")
        return total_saved

scraper_manager = ScraperManager()
