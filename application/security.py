"""Security contracts for the management API.

Concrete JWT and Persis/Neo4j adapters are injected at the application boundary.
The core never decodes unverified tokens or grants access by default.
"""

from dataclasses import dataclass
from typing import Protocol

from data_contracts.models import AccessContext


@dataclass(frozen=True)
class AuthenticatedPrincipal:
    """Identity established by a trusted token-validation adapter."""

    access_context: AccessContext
    token_id: str | None = None


class IdentityProvider(Protocol):
    async def authenticate(self, bearer_token: str) -> AuthenticatedPrincipal:
        """Validate token signature, issuer, audience, expiry and identity claims."""
        ...


class AuthorizationProvider(Protocol):
    async def can_access_management_reports(
        self,
        access_context: AccessContext,
    ) -> bool:
        """Resolve report access through the authoritative Persis permission source."""
        ...
