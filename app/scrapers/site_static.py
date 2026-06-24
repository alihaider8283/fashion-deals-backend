import httpx
from bs4 import BeautifulSoup
from typing import List
from app.scrapers.base import BaseScraper
from app.models.deal import DealCreate
from app.utils.anti_block import get_random_headers, random_delay
from app.utils.logger import logger

class StaticSiteScraper(BaseScraper):
    name = "StaticFashionSite"
    target_url = "https://www.daraz.pk/#hp-flash-sale"

    async def scrape(self) -> List[DealCreate]:
        deals = []
        logger.info(f"[{self.name}] Starting BS4 scrape...")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(self.target_url, headers=get_random_headers(), timeout=15.0)
                response.raise_for_status()
                
            soup = BeautifulSoup(response.text, "html.parser")
            items = soup.select(".product-item")
            
            for item in items:
                try:
                    brand = item.select_one(".product-brand").text
                    title = item.select_one(".product-title").text
                    price_el = item.select_one(".price-discount")
                    img = item.select_one("img")
                    
                    deals.append(DealCreate(
                        brand=brand,
                        title=title,
                        discount=price_el.text if price_el else None,
                        image_url=img["src"] if img and img.has_attr("src") else None,
                        source_url=self.target_url,
                        store_name="Example Static Store"
                    ))
                except Exception as e:
                    logger.warning(f"[{self.name}] Failed to parse item: {e}")
                    
            await random_delay()
        except Exception as e:
            logger.error(f"[{self.name}] HTTP/BS4 error: {e}")
            
        return deals
