from pydantic import BaseModel
from typing import Dict, Any, Optional

class TourBase(BaseModel):
    title: str
    image_url: str | None = None
    description: str | None = None
    schedule: Dict[str, Any] | None = None # JSON поле
    price: float
    location: str
    duration: str

class TourCreate(TourBase):
    company_id: int

class TourResponse(TourBase):
    id: int
    company_id: int
    rating: float

    class Config:
        from_attributes = True