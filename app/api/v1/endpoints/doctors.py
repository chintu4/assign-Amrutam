from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.db.session import get_db
from app.models.common import UserRole
from app.schemas.doctor import DoctorCreate, DoctorRead, SlotCreate, SlotRead
from app.services.audit import write_audit_log
from app.services.doctor import create_availability_slot, create_doctor_profile

router = APIRouter()


@router.post("", response_model=DoctorRead, status_code=status.HTTP_201_CREATED)
async def create_doctor(
    payload: DoctorCreate,
    request: Request,
    session: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(UserRole.admin, UserRole.staff)),
):
    try:
        doctor = await create_doctor_profile(session, **payload.model_dump())
        await write_audit_log(
            session,
            actor_id=None,
            action="doctor.create",
            resource_type="doctor",
            resource_id=str(doctor.id),
            payload=payload.model_dump(),
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        await session.commit()
    except ValueError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return DoctorRead.model_validate(doctor, from_attributes=True)


@router.post(
    "/{doctor_id}/availability", response_model=SlotRead, status_code=status.HTTP_201_CREATED
)
async def create_slot(
    doctor_id: str,
    payload: SlotCreate,
    request: Request,
    session: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(UserRole.doctor, UserRole.admin, UserRole.staff)),
):
    try:
        slot = await create_availability_slot(session, doctor_id=doctor_id, **payload.model_dump())
        await write_audit_log(
            session,
            actor_id=None,
            action="slot.create",
            resource_type="availability_slot",
            resource_id=str(slot.id),
            payload=payload.model_dump(),
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        await session.commit()
    except ValueError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return SlotRead.model_validate(slot, from_attributes=True)


@router.get("/{doctor_id}/availability", response_model=list[SlotRead])
async def list_slots(doctor_id: str, session: AsyncSession = Depends(get_db)):
    from sqlalchemy import select

    from app.models.doctor import AvailabilitySlot

    result = await session.scalars(
        select(AvailabilitySlot)
        .where(AvailabilitySlot.doctor_id == doctor_id)
        .order_by(AvailabilitySlot.start_time.asc())
    )
    return [SlotRead.model_validate(slot, from_attributes=True) for slot in result.all()]
