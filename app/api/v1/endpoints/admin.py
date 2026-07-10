from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.db.session import get_db
from app.models.common import UserRole
from app.schemas.analytics import AnalyticsSummary
from app.services.consultation import analytics_summary

router = APIRouter()


@router.get("/analytics", response_model=AnalyticsSummary)
async def analytics(
    session: AsyncSession = Depends(get_db), _: object = Depends(require_roles(UserRole.admin))
):
    summary = await analytics_summary(session)
    return AnalyticsSummary(**summary)
