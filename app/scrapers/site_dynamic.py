from playwright.async_api import async_playwright
from typing import List
from app.scrapers.base import BaseScraper
from app.models.deal import DealCreate
from app.utils.anti_block import get_random_headers, random_delay
from app.utils.logger import logger

class DynamicSiteScraper(BaseScraper):
    name = "DynamicFashionSite"
    target_url = "https://www.daraz.pk/#hp-flash-sale"

    async def scrape(self) -> List[DealCreate]:
        deals = []
        logger.info(f"[{self.name}] Starting Playwright scrape...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=get_random_headers()["User-Agent"])
            page = await context.new_page()
            
            try:
                await page.goto(self.target_url, timeout=30000)
                await page.wait_for_selector(".deal-card", timeout=10000)
                
                cards = await page.query_selector_all(".deal-card")
                for card in cards:
                    try:
                        brand = await card.query_selector(".brand-name")
                        title = await card.query_selector(".deal-title")
                        discount = await card.query_selector(".discount-badge")
                        img = await card.query_selector("img")
                        
                        deals.append(DealCreate(
                            brand=await brand.inner_text() if brand else "Unknown",
                            title=await title.inner_text() if title else "",
                            discount=await discount.inner_text() if discount else None,
                            image_url=await img.get_attribute("src") if img else None,
                            source_url=self.target_url,
                            store_name="Example Dynamic Store"
                        ))
                    except Exception as e:
                        logger.warning(f"[{self.name}] Failed to parse card: {e}")
                        
                await random_delay()
            except Exception as e:
                logger.error(f"[{self.name}] Playwright error: {e}")
            finally:
                await browser.close()
                
        return deals
