from pydantic import BaseModel


class AnalyticsSummary(BaseModel):
    active_doctors: int
    bookings_today: int
    consultations_today: int
    completed_consultations: int
    captured_payments_total: int
