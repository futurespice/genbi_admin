from typing import List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.api import deps
from app.db.session import get_db
from app.models.review import Review, ReviewTargetType
from app.models.tour import Tour
from app.models.company import Company
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewResponse

router = APIRouter()


@router.post("/", response_model=ReviewResponse)
async def create_review(
        review_in: ReviewCreate,
        current_user: User = Depends(deps.get_current_active_user),
        db: AsyncSession = Depends(get_db)
) -> Any:
    if review_in.rating < 1 or review_in.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")

    # Валидация target_id
    if review_in.target_type == ReviewTargetType.TOUR:
        res = await db.execute(select(Tour).filter(Tour.id == review_in.target_id))
        if not res.scalars().first():
            raise HTTPException(status_code=404, detail="Tour not found")

        # Для SQL: заполняем tour_id, company_id = None
        review_data = review_in.model_dump()
        review = Review(
            **review_data,
            tour_id=review_in.target_id,
            company_id=None,
            author_id=current_user.id
        )

    elif review_in.target_type == ReviewTargetType.COMPANY:
        res = await db.execute(select(Company).filter(Company.id == review_in.target_id))
        if not res.scalars().first():
            raise HTTPException(status_code=404, detail="Company not found")

        # Для SQL: заполняем company_id, tour_id = None
        review_data = review_in.model_dump()
        review = Review(
            **review_data,
            company_id=review_in.target_id,
            tour_id=None,
            author_id=current_user.id
        )

    db.add(review)
    await db.commit()
    await db.refresh(review)
    return review


@router.get("/", response_model=List[ReviewResponse])
async def read_reviews(
        target_type: Optional[ReviewTargetType] = None,
        target_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100,
        db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Review)

    if target_type:
        query = query.filter(Review.target_type == target_type)
    if target_id:
        # Поскольку у нас два поля (tour_id и company_id),
        # фильтрация зависит от типа
        if target_type == ReviewTargetType.TOUR:
            query = query.filter(Review.tour_id == target_id)
        elif target_type == ReviewTargetType.COMPANY:
            query = query.filter(Review.company_id == target_id)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/{review_id}/moderate", response_model=ReviewResponse)
async def moderate_review(
        review_id: int,
        current_user: User = Depends(deps.get_current_admin),
        db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Review).filter(Review.id == review_id))
    review = result.scalars().first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    review.is_moderated = True
    db.add(review)
    await db.commit()
    await db.refresh(review)
    return review