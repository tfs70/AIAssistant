"""HTTP request models for management reporting."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from application.reporting.contracts import (
    FilterOperator,
    ReportChartType,
    SortDirection,
)


class StrictRequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ReportFilterRequest(StrictRequestModel):
    filter_id: str = Field(min_length=1)
    operator: FilterOperator
    value: Any


class ReportSortRequest(StrictRequestModel):
    field_id: str = Field(min_length=1)
    direction: SortDirection = SortDirection.DESC


class ReportQueryRequest(StrictRequestModel):
    report_id: str = Field(min_length=1)
    metric_ids: list[str] = Field(min_length=1)
    dimension_ids: list[str] = Field(default_factory=list)
    filters: list[ReportFilterRequest] = Field(default_factory=list)
    sort: list[ReportSortRequest] = Field(default_factory=list)
    limit: int | None = Field(default=None, gt=0, le=500)
    offset: int = Field(default=0, ge=0, le=10_000_000)
    chart_type: ReportChartType = ReportChartType.TABLE
