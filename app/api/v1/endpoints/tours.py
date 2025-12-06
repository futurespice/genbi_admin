from typing import List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.api import deps
from app.db.session import get_db
from app.models.tour import Tour
from app.models.company import Company
from app.models.user import UserRole, User
from app.schemas.tour import TourCreate, TourResponse

router = APIRouter()


@router.post("/", response_model=TourResponse)
async def create_tour(
        tour_in: TourCreate,
        current_user: User = Depends(deps.get_current_active_user),
        db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Создать тур.
    Проверка: пользователь должен быть владельцем компании или админом.
    """
    result = await db.execute(select(Company).filter(Company.id == tour_in.company_id))
    company = result.scalars().first()

    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    if company.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to add tours to this company"
        )

    tour = Tour(**tour_in.model_dump())
    db.add(tour)
    await db.commit()
    await db.refresh(tour)
    return tour


@router.get("/", response_model=List[TourResponse])
async def read_tours(
        db: AsyncSession = Depends(get_db),
        skip: int = 0,
        limit: int = 100,
        location: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        sort_by: Optional[str] = Query(None, enum=["price_asc", "price_desc", "rating"]),
) -> Any:
    query = select(Tour)

    if location:
        query = query.filter(Tour.location.ilike(f"%{location}%"))
    if min_price:
        query = query.filter(Tour.price >= min_price)
    if max_price:
        query = query.filter(Tour.price <= max_price)

    if sort_by == "price_asc":
        query = query.order_by(Tour.price.asc())
    elif sort_by == "price_desc":
        query = query.order_by(Tour.price.desc())
    elif sort_by == "rating":
        query = query.order_by(Tour.rating.desc())

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{tour_id}", response_model=TourResponse)
async def read_tour(
        tour_id: int,
        db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Tour).filter(Tour.id == tour_id))
    tour = result.scalars().first()
    if not tour:
        raise HTTPException(status_code=404, detail="Tour not found")
    return tour