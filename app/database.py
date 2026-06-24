from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client = AsyncIOMotorClient(settings.MONGO_URI)
db = client[settings.DB_NAME]
deals_collection = db["deals"]

async def init_db():
    await deals_collection.create_index("brand")
    await deals_collection.create_index("created_at")
    await deals_collection.create_index("location")
    await deals_collection.create_index(
        [("title", 1), ("brand", 1), ("source_url", 1)], 
        unique=True, 
        name="unique_deal_idx"
    )
    await deals_collection.create_index([("coordinates", "2dsphere")])
