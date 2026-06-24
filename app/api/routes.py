from fastapi import APIRouter, Query, HTTPException, Header, Depends
from typing import List
from app.database import deals_collection
from app.models.deal import DealDB
from app.scrapers.manager import scraper_manager
from app.config import settings

router = APIRouter()

def verify_admin_key(x_admin_key: str = Header(...)):
    if x_admin_key != settings.ADMIN_API_KEY:
        raise HTTPException(status_code=403, detail="Invalid admin key")

@router.get("/deals", response_model=List[DealDB])
async def get_latest_deals(
    limit: int = Query(20, le=100), 
    skip: int = Query(0, ge=0)
):
    cursor = deals_collection.find().sort("created_at", -1).skip(skip).limit(limit)
    return await cursor.to_list(length=limit)

@router.get("/deals/nearby", response_model=List[DealDB])
async def get_nearby_deals(
    lat: float = Query(...), 
    lon: float = Query(...), 
    max_distance_km: int = Query(50, le=500),
    limit: int = Query(20, le=100)
):
    pipeline = [
        {
            "$geoNear": {
                "near": {"type": "Point", "coordinates": [lon, lat]},
                "distanceField": "distance",
                "maxDistance": max_distance_km * 1000,
                "spherical": True,
                "query": {"coordinates": {"$exists": True}}
            }
        },
        {"$limit": limit}
    ]
    results = await deals_collection.aggregate(pipeline).to_list(length=limit)
    return results

@router.get("/deals/brand/{brand}", response_model=List[DealDB])
async def get_deals_by_brand(brand: str, limit: int = Query(20, le=100)):
    cursor = deals_collection.find(
        {"brand": {"$regex": brand, "$options": "i"}}
    ).sort("created_at", -1).limit(limit)
    return await cursor.to_list(length=limit)

@router.post("/scrape/run")
async def trigger_scrape(admin_key: str = Depends(verify_admin_key)):
    import asyncio
    asyncio.create_task(scraper_manager.run_all())
    return {"message": "Scraping job triggered successfully"}
