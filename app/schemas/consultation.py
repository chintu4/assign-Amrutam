from datetime import datetime

from pydantic import BaseModel, Field


class BookingCreate(BaseModel):
    slot_id: str
    reason: str = Field(min_length=3, max_length=255)


class ConsultationRead(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    slot_id: str
    status: str
    reason: str
    notes: str | None = None
    diagnosis: str | None = None
    follow_up_at: datetime | None = None


class ConsultationComplete(BaseModel):
    notes: str | None = None
    diagnosis: str | None = None
    follow_up_at: datetime | None = None


class PrescriptionCreate(BaseModel):
    medication: str
    dosage: str
    instructions: str | None = None
    quantity: int = 1


class PaymentCreate(BaseModel):
    amount: int
    currency: str = "INR"
    provider: str | None = None
    provider_reference: str | None = None
