from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.api import deps
from app.db.session import get_db
from app.models.booking import Booking, BookingStatus
from app.models.tour import Tour
from app.models.user import User, UserRole
from app.schemas.booking import BookingCreate, BookingResponse, BookingUpdate

router = APIRouter()


@router.post("/", response_model=BookingResponse)
async def create_booking(
        booking_in: BookingCreate,
        current_user: User = Depends(deps.get_current_active_user),
        db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Tour).filter(Tour.id == booking_in.tour_id))
    tour = result.scalars().first()
    if not tour:
        raise HTTPException(status_code=404, detail="Tour not found")

    booking = Booking(
        **booking_in.model_dump(),
        user_id=current_user.id,
        status=BookingStatus.PENDING
    )
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    return booking


@router.get("/", response_model=List[BookingResponse])
async def read_bookings(
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(deps.get_current_active_user),
        db: AsyncSession = Depends(get_db)
) -> Any:
    query = select(Booking)

    if current_user.role != UserRole.ADMIN:
        query = query.filter(Booking.user_id == current_user.id)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/{booking_id}/status", response_model=BookingResponse)
async def update_booking_status(
        booking_id: int,
        status_update: BookingUpdate,
        current_user: User = Depends(deps.get_current_active_user),
        db: AsyncSession = Depends(get_db)
) -> Any:
    # Подгружаем тур и компанию для проверки владельца
    query = (
        select(Booking)
        .options(selectinload(Booking.tour).selectinload(Tour.company))
        .filter(Booking.id == booking_id)
    )
    result = await db.execute(query)
    booking = result.scalars().first()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    is_admin = current_user.role == UserRole.ADMIN
    is_owner = booking.tour.company.owner_id == current_user.id

    if not (is_admin or is_owner):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to change status"
        )

    booking.status = status_update.status
    db.add(booking)
    await db.commit()
    await db.refresh(booking)
    return booking