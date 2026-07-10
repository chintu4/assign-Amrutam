from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.doctor import DoctorRead
from app.services.doctor import search_doctors

router = APIRouter()


@router.get("/doctors", response_model=list[DoctorRead])
async def doctor_search(
    specialty: str | None = None,
    city: str | None = None,
    available_from: datetime | None = None,
    available_to: datetime | None = None,
    session: AsyncSession = Depends(get_db),
):
    doctors = await search_doctors(
        session,
        specialty=specialty,
        city=city,
        available_from=available_from,
        available_to=available_to,
    )
    return [DoctorRead.model_validate(doctor, from_attributes=True) for doctor in doctors]
