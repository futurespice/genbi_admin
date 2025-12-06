from pydantic import BaseModel
from datetime import datetime
from app.models.enums import BookingStatus

class BookingBase(BaseModel):
    tour_id: int
    participants_count: int = 1
    date: datetime

class BookingCreate(BookingBase):
    pass

class BookingUpdate(BaseModel):
    status: BookingStatus

class BookingResponse(BookingBase):
    id: int
    user_id: int
    status: BookingStatus
    created_at: datetime

    class Config:
        from_attributes = True