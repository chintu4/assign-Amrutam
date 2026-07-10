from fastapi import APIRouter, Response

from app.core.observability import render_metrics

router = APIRouter()


@router.get("/metrics")
async def metrics() -> Response:
    content_type, payload = render_metrics()
    return Response(content=payload, media_type=content_type)
