"""Authenticated management API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder

from api.dependencies import require_management_report_access
from api.models import ReportQueryRequest
from application.reporting.contracts import (
    FilterClause,
    ReportQueryPlan,
    ReportValidationError,
    SortClause,
)
from application.reporting.results import ManagementReportResult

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


@router.post("/reports/query")
async def query_management_report(
    payload: ReportQueryRequest,
    request: Request,
    principal=Depends(require_management_report_access),
):
    """Execute one approved report plan within the verified user's scope."""
    reporting_service = getattr(request.app.state, "reporting_service", None)
    if reporting_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Reporting service is not configured.",
        )

    plan = ReportQueryPlan(
        report_id=payload.report_id,
        metric_ids=tuple(payload.metric_ids),
        dimension_ids=tuple(payload.dimension_ids),
        filters=tuple(
            FilterClause(item.filter_id, item.operator, item.value)
            for item in payload.filters
        ),
        sort=tuple(
            SortClause(item.field_id, item.direction)
            for item in payload.sort
        ),
        limit=payload.limit,
        offset=payload.offset,
        chart_type=payload.chart_type,
    )

    try:
        result = await reporting_service.execute(plan, principal.access_context)
    except ReportValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "code": exc.issue.code,
                "message": exc.issue.message,
                "field": exc.issue.field,
            },
        ) from None
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The report could not be executed.",
        ) from None

    if not isinstance(result, ManagementReportResult):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The reporting provider returned an invalid result.",
        )

    return jsonable_encoder(result)
