from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.api import deps
from app.db.session import get_db
from app.models.company import Company
from app.models.user import User
from app.schemas.company import CompanyCreate, CompanyResponse

router = APIRouter()

@router.post("/", response_model=CompanyResponse)
async def create_company(
    company_in: CompanyCreate,
    current_user: User = Depends(deps.get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Создать новую компанию. Владельцем становится текущий пользователь.
    """
    result = await db.execute(select(Company).filter(Company.name == company_in.name))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Company with this name already exists")

    company = Company(
        **company_in.model_dump(),
        owner_id=current_user.id
    )
    db.add(company)
    await db.commit()
    await db.refresh(company)
    return company

@router.get("/", response_model=List[CompanyResponse])
async def read_companies(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Company).offset(skip).limit(limit))
    return result.scalars().all()

@router.get("/{company_id}", response_model=CompanyResponse)
async def read_company(
    company_id: int,
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Company).filter(Company.id == company_id))
    company = result.scalars().first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company