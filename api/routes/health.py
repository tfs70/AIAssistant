"""Health endpoints for the API host."""

from fastapi import APIRouter, Request, Response, status

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def liveness():
    """Report that the API process is alive."""
    return {"status": "alive"}


@router.get("/health/ready")
async def readiness(request: Request, response: Response):
    """Report whether application resources were initialized."""
    if getattr(request.app.state, "resources", None) is None:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "not_ready"}

    return {"status": "ready"}
