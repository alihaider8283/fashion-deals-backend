from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class DealBase(BaseModel):
    brand: str
    title: str
    discount: Optional[str] = None
    image_url: Optional[str] = None
    location: Optional[str] = None
    store_name: Optional[str] = None
    source_url: str

class DealCreate(DealBase):
    coordinates: Optional[List[float]] = None 

class DealDB(DealCreate):
    id: str = Field(alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}
