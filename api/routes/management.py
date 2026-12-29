"""Authenticated management API endpoints."""

from fastapi import APIRouter, Depends

from api.dependencies import require_management_report_access

router = APIRouter(prefix="/api/v1", tags=["management"])


@router.get("/session")
async def get_session(principal=Depends(require_management_report_access)):
    """Return the authenticated scope after report permission is verified."""
    access = principal.access_context
    return {
        "user_id": access.user_id,
        "company_id": access.company_id,
        "permissions": ["management_reports"],
    }
