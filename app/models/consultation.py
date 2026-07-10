from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import ConsultationStatus, PaymentStatus, TimestampMixin, UUIDMixin


class Consultation(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "consultations"

    patient_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    doctor_id: Mapped[str] = mapped_column(
        ForeignKey("doctors.id", ondelete="CASCADE"), index=True, nullable=False
    )
    slot_id: Mapped[str] = mapped_column(
        ForeignKey("availability_slots.id", ondelete="RESTRICT"), unique=True, nullable=False
    )
    status: Mapped[ConsultationStatus] = mapped_column(
        Enum(ConsultationStatus, name="consultation_status"),
        default=ConsultationStatus.scheduled,
        nullable=False,
    )
    reason: Mapped[str] = mapped_column(String(255), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)
    follow_up_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    patient = relationship("User")
    doctor = relationship("Doctor", back_populates="consultations")
    slot = relationship("AvailabilitySlot")
    prescriptions = relationship(
        "Prescription", back_populates="consultation", cascade="all, delete-orphan"
    )
    payment = relationship(
        "Payment", back_populates="consultation", uselist=False, cascade="all, delete-orphan"
    )


class Prescription(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "prescriptions"

    consultation_id: Mapped[str] = mapped_column(
        ForeignKey("consultations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    medication: Mapped[str] = mapped_column(String(255), nullable=False)
    dosage: Mapped[str] = mapped_column(String(255), nullable=False)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    issued_by: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )

    consultation = relationship("Consultation", back_populates="prescriptions")
    issuer = relationship("User")


class Payment(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "payments"

    consultation_id: Mapped[str] = mapped_column(
        ForeignKey("consultations.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, name="payment_status"), default=PaymentStatus.pending, nullable=False
    )
    provider: Mapped[str | None] = mapped_column(String(120), nullable=True)
    provider_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)

    consultation = relationship("Consultation", back_populates="payment")
