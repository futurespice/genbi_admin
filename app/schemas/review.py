from pydantic import BaseModel
from datetime import datetime
from app.models.enums import ReviewTargetType

class ReviewBase(BaseModel):
    target_type: ReviewTargetType
    target_id: int
    rating: int
    comment: str | None = None

class ReviewCreate(ReviewBase):
    pass

class ReviewResponse(ReviewBase):
    id: int
    author_id: int
    created_at: datetime
    is_moderated: bool

    class Config:
        from_attributes = True