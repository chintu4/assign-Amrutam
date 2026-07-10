from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    auth,
    bookings,
    consultations,
    doctors,
    health,
    metrics,
    search,
)

router = APIRouter()
router.include_router(health.router, tags=["health"])
router.include_router(metrics.router, tags=["observability"])
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(doctors.router, prefix="/doctors", tags=["doctors"])
router.include_router(bookings.router, prefix="/bookings", tags=["bookings"])
router.include_router(consultations.router, prefix="/consultations", tags=["consultations"])
router.include_router(search.router, prefix="/search", tags=["search"])
router.include_router(admin.router, prefix="/admin", tags=["admin"])
