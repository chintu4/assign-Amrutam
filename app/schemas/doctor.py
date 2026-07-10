from datetime import datetime

from pydantic import BaseModel


class DoctorCreate(BaseModel):
    user_id: str
    specialty: str
    license_number: str
    biography: str | None = None
    city: str
    languages: str | None = None
    consultation_fee: int = 0


class DoctorRead(BaseModel):
    id: str
    user_id: str
    specialty: str
    license_number: str
    biography: str | None
    city: str
    languages: str | None
    consultation_fee: int
    rating: float
    is_verified: bool


class SlotCreate(BaseModel):
    start_time: datetime
    end_time: datetime
    notes: str | None = None


class SlotRead(BaseModel):
    id: str
    doctor_id: str
    start_time: datetime
    end_time: datetime
    status: str
