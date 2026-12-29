"""Dependencies enforcing authentication and authorization fail-closed."""

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from application.security import (
    AuthenticatedPrincipal,
    AuthorizationProvider,
    IdentityProvider,
)

_bearer_scheme = HTTPBearer(auto_error=False)


async def get_authenticated_principal(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> AuthenticatedPrincipal:
    identity_provider: IdentityProvider | None = getattr(
        request.app.state,
        "identity_provider",
        None,
    )

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer authentication is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if identity_provider is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Identity provider is not configured.",
        )

    try:
        return await identity_provider.authenticate(credentials.credentials)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The supplied access token is invalid.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


async def require_management_report_access(
    request: Request,
    principal: AuthenticatedPrincipal = Depends(get_authenticated_principal),
):
    authorization_provider: AuthorizationProvider | None = getattr(
        request.app.state,
        "authorization_provider",
        None,
    )

    if authorization_provider is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authorization provider is not configured.",
        )

    try:
        allowed = await authorization_provider.can_access_management_reports(
            principal.access_context
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authorization could not be verified.",
        ) from None

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to management reports is denied.",
        )

    return principal
