from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import SlotStatus, TimestampMixin, UUIDMixin


class Doctor(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "doctors"

    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    specialty: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    license_number: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    biography: Mapped[str | None] = mapped_column(Text, nullable=True)
    city: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    languages: Mapped[str | None] = mapped_column(String(255), nullable=True)
    consultation_fee: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="doctor_profile")
    availability_slots = relationship(
        "AvailabilitySlot", back_populates="doctor", cascade="all, delete-orphan"
    )
    consultations = relationship("Consultation", back_populates="doctor")


class AvailabilitySlot(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "availability_slots"

    doctor_id: Mapped[str] = mapped_column(
        ForeignKey("doctors.id", ondelete="CASCADE"), index=True, nullable=False
    )
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[SlotStatus] = mapped_column(
        Enum(SlotStatus, name="slot_status"), default=SlotStatus.available, nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    doctor = relationship("Doctor", back_populates="availability_slots")
