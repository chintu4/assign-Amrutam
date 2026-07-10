from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import IdempotencyRecord
from app.models.common import ConsultationStatus, PaymentStatus, SlotStatus
from app.models.consultation import Consultation, Payment, Prescription
from app.models.doctor import AvailabilitySlot


async def book_consultation(
    session: AsyncSession,
    *,
    patient_id: str,
    slot_id: str,
    reason: str,
) -> Consultation:
    slot = await session.scalar(
        select(AvailabilitySlot).where(AvailabilitySlot.id == slot_id).with_for_update()
    )
    if not slot:
        raise ValueError("Slot not found")
    if slot.status != SlotStatus.available:
        raise ValueError("Slot already booked")

    consultation = Consultation(
        patient_id=patient_id,
        doctor_id=str(slot.doctor_id),
        slot_id=slot_id,
        reason=reason,
        status=ConsultationStatus.scheduled,
    )
    slot.status = SlotStatus.booked
    session.add(consultation)
    await session.flush()
    return consultation


async def complete_consultation(
    session: AsyncSession,
    *,
    consultation_id: str,
    notes: str | None,
    diagnosis: str | None,
    follow_up_at: datetime | None,
) -> Consultation:
    consultation = await session.get(Consultation, consultation_id)
    if not consultation:
        raise ValueError("Consultation not found")
    consultation.status = ConsultationStatus.completed
    consultation.notes = notes
    consultation.diagnosis = diagnosis
    consultation.follow_up_at = follow_up_at
    await session.flush()
    return consultation


async def add_prescription(
    session: AsyncSession,
    *,
    consultation_id: str,
    issued_by: str,
    medication: str,
    dosage: str,
    instructions: str | None,
    quantity: int,
) -> Prescription:
    prescription = Prescription(
        consultation_id=consultation_id,
        issued_by=issued_by,
        medication=medication,
        dosage=dosage,
        instructions=instructions,
        quantity=quantity,
    )
    session.add(prescription)
    await session.flush()
    return prescription


async def record_payment(
    session: AsyncSession,
    *,
    consultation_id: str,
    amount: int,
    currency: str,
    provider: str | None,
    provider_reference: str | None,
) -> Payment:
    payment = Payment(
        consultation_id=consultation_id,
        amount=amount,
        currency=currency,
        provider=provider,
        provider_reference=provider_reference,
        status=PaymentStatus.captured,
    )
    session.add(payment)
    await session.flush()
    return payment


async def analytics_summary(session: AsyncSession) -> dict[str, int]:
    today = func.date(func.now())
    active_doctors = await session.scalar(
        select(func.count())
        .select_from(AvailabilitySlot)
        .where(AvailabilitySlot.status == SlotStatus.available)
    )
    bookings_today = await session.scalar(
        select(func.count())
        .select_from(Consultation)
        .where(func.date(Consultation.created_at) == today)
    )
    consultations_today = await session.scalar(
        select(func.count())
        .select_from(Consultation)
        .where(func.date(Consultation.created_at) == today)
    )
    completed_consultations = await session.scalar(
        select(func.count())
        .select_from(Consultation)
        .where(Consultation.status == ConsultationStatus.completed)
    )
    captured_payments_total = await session.scalar(
        select(func.coalesce(func.sum(Payment.amount), 0))
        .select_from(Payment)
        .where(Payment.status == PaymentStatus.captured)
    )
    return {
        "active_doctors": int(active_doctors or 0),
        "bookings_today": int(bookings_today or 0),
        "consultations_today": int(consultations_today or 0),
        "completed_consultations": int(completed_consultations or 0),
        "captured_payments_total": int(captured_payments_total or 0),
    }


async def get_idempotent_record(session: AsyncSession, *, user_id: str, route: str, key: str):
    return await session.scalar(
        select(IdempotencyRecord).where(
            IdempotencyRecord.user_id == user_id,
            IdempotencyRecord.route == route,
            IdempotencyRecord.idempotency_key == key,
        )
    )
