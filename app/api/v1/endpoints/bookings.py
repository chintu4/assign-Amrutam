from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.security import request_hash
from app.db.session import get_db
from app.models.audit import IdempotencyRecord
from app.schemas.consultation import BookingCreate, ConsultationRead
from app.services.audit import write_audit_log
from app.services.consultation import book_consultation, get_idempotent_record

router = APIRouter()


@router.post("", response_model=ConsultationRead, status_code=status.HTTP_201_CREATED)
async def create_booking(
    payload: BookingCreate,
    request: Request,
    session: AsyncSession = Depends(get_db),
    user=Depends(get_current_user),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    if not idempotency_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Idempotency-Key header is required"
        )

    route = "/bookings"
    payload_dict = payload.model_dump()
    existing = await get_idempotent_record(
        session, user_id=str(user.id), route=route, key=idempotency_key
    )
    if existing:
        if existing.request_hash != request_hash(payload_dict):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Idempotency key reuse with different payload",
            )
        return ConsultationRead.model_validate(existing.response_body)

    try:
        consultation = await book_consultation(session, patient_id=str(user.id), **payload_dict)
        response = ConsultationRead.model_validate(consultation, from_attributes=True)
        session.add(
            IdempotencyRecord(
                user_id=str(user.id),
                idempotency_key=idempotency_key,
                route=route,
                request_hash=request_hash(payload_dict),
                response_code=status.HTTP_201_CREATED,
                response_body=response.model_dump(mode="json"),
            )
        )
        await write_audit_log(
            session,
            actor_id=str(user.id),
            action="booking.create",
            resource_type="consultation",
            resource_id=str(consultation.id),
            payload=payload_dict,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        await session.commit()
        return response
    except ValueError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
