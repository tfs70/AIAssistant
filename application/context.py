"""Application-level request context.

This context is created only after the server-side identity boundary has
validated the caller. Persistence repositories receive only AccessContext.
"""

from dataclasses import dataclass

from data_contracts.models import AccessContext


@dataclass(frozen=True)
class RequestContext:
    """Trusted context for one application request."""

    access_context: AccessContext
    correlation_id: str
    domain_id: str
