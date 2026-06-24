from abc import ABC, abstractmethod
from typing import List
from app.models.deal import DealCreate
from app.utils.logger import logger
from app.database import deals_collection
from pymongo.errors import DuplicateKeyError
import re

class BaseScraper(ABC):
    name: str = "BaseScraper"

    @abstractmethod
    async def scrape(self) -> List[DealCreate]:
        pass

    def clean_text(self, text: str) -> str:
        if not text: return ""
        return re.sub(r'\s+', ' ', text).strip()

    def standardize_discount(self, discount: str) -> str:
        if not discount: return None
        discount = self.clean_text(discount).lower()
        return discount.title()

    async def save_deals(self, deals: List[DealCreate]):
        saved_count = 0
        duplicate_count = 0
        
        for deal in deals:
            deal.brand = self.clean_text(deal.brand)
            deal.title = self.clean_text(deal.title)
            deal.discount = self.standardize_discount(deal.discount)
            
            if not deal.brand or not deal.title:
                continue

            try:
                await deals_collection.insert_one(deal.model_dump())
                saved_count += 1
            except DuplicateKeyError:
                duplicate_count += 1
            except Exception as e:
                logger.error(f"Error saving deal {deal.title}: {e}")

        logger.info(f"[{self.name}] Saved: {saved_count}, Duplicates skipped: {duplicate_count}")
        return saved_count
