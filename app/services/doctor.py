from datetime import datetime

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.common import SlotStatus
from app.models.doctor import AvailabilitySlot, Doctor


async def create_doctor_profile(session: AsyncSession, **doctor_data) -> Doctor:
    doctor = Doctor(**doctor_data)
    session.add(doctor)
    await session.flush()
    return doctor


async def create_availability_slot(
    session: AsyncSession,
    *,
    doctor_id: str,
    start_time: datetime,
    end_time: datetime,
    notes: str | None = None,
) -> AvailabilitySlot:
    doctor = await session.get(Doctor, doctor_id)
    if not doctor:
        raise ValueError("Doctor not found")

    overlapping = await session.scalar(
        select(AvailabilitySlot.id).where(
            AvailabilitySlot.doctor_id == doctor_id,
            AvailabilitySlot.status != SlotStatus.blocked,
            or_(
                and_(
                    AvailabilitySlot.start_time <= start_time,
                    AvailabilitySlot.end_time > start_time,
                ),
                and_(AvailabilitySlot.start_time < end_time, AvailabilitySlot.end_time >= end_time),
                and_(
                    AvailabilitySlot.start_time >= start_time, AvailabilitySlot.end_time <= end_time
                ),
            ),
        )
    )
    if overlapping:
        raise ValueError("Overlapping slot")

    slot = AvailabilitySlot(
        doctor_id=doctor_id, start_time=start_time, end_time=end_time, notes=notes
    )
    session.add(slot)
    await session.flush()
    return slot


async def search_doctors(
    session: AsyncSession,
    *,
    specialty: str | None = None,
    city: str | None = None,
    available_from: datetime | None = None,
    available_to: datetime | None = None,
) -> list[Doctor]:
    query = select(Doctor)
    filters = []
    if specialty:
        filters.append(Doctor.specialty.ilike(f"%{specialty}%"))
    if city:
        filters.append(Doctor.city.ilike(f"%{city}%"))
    if available_from or available_to:
        query = query.join(AvailabilitySlot)
        filters.append(AvailabilitySlot.status == SlotStatus.available)
        if available_from:
            filters.append(AvailabilitySlot.start_time >= available_from)
        if available_to:
            filters.append(AvailabilitySlot.end_time <= available_to)

    if filters:
        query = query.where(*filters)
    result = await session.scalars(
        query.distinct().order_by(Doctor.rating.desc(), Doctor.created_at.desc())
    )
    return list(result.all())
