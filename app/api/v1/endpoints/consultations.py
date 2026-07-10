from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.common import UserRole
from app.schemas.consultation import (
    ConsultationComplete,
    ConsultationRead,
    PaymentCreate,
    PrescriptionCreate,
)
from app.services.audit import write_audit_log
from app.services.consultation import add_prescription, complete_consultation, record_payment

router = APIRouter()


@router.post("/{consultation_id}/complete", response_model=ConsultationRead)
async def complete(
    consultation_id: str,
    payload: ConsultationComplete,
    request: Request,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_roles(UserRole.doctor, UserRole.admin)),
):
    try:
        consultation = await complete_consultation(
            session, consultation_id=consultation_id, **payload.model_dump()
        )
        await write_audit_log(
            session,
            actor_id=str(user.id),
            action="consultation.complete",
            resource_type="consultation",
            resource_id=consultation_id,
            payload=payload.model_dump(),
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        await session.commit()
    except ValueError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ConsultationRead.model_validate(consultation, from_attributes=True)


@router.post("/{consultation_id}/prescriptions")
async def prescribe(
    consultation_id: str,
    payload: PrescriptionCreate,
    request: Request,
    session: AsyncSession = Depends(get_db),
    user=Depends(require_roles(UserRole.doctor, UserRole.admin)),
):
    prescription = await add_prescription(
        session, consultation_id=consultation_id, issued_by=str(user.id), **payload.model_dump()
    )
    await write_audit_log(
        session,
        actor_id=str(user.id),
        action="prescription.create",
        resource_type="prescription",
        resource_id=str(prescription.id),
        payload=payload.model_dump(),
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    await session.commit()
    return {"id": str(prescription.id), "consultation_id": consultation_id}


@router.post("/{consultation_id}/payments")
async def pay(
    consultation_id: str,
    payload: PaymentCreate,
    request: Request,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
):
    payment = await record_payment(session, consultation_id=consultation_id, **payload.model_dump())
    await write_audit_log(
        session,
        actor_id=str(user.id),
        action="payment.capture",
        resource_type="payment",
        resource_id=str(payment.id),
        payload=payload.model_dump(),
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    await session.commit()
    return {"id": str(payment.id), "status": payment.status.value}
