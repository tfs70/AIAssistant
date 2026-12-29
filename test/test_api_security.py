from fastapi.testclient import TestClient

from api.main import create_app
from application.security import AuthenticatedPrincipal
from data_contracts.models import AccessContext


class FakeResources:
    async def close(self):
        pass


class FakeIdentityProvider:
    async def authenticate(self, bearer_token):
        if bearer_token != "valid-token":
            raise ValueError("invalid token")
        return AuthenticatedPrincipal(
            access_context=AccessContext(company_id="company-1", user_id="user-1")
        )


class FakeAuthorizationProvider:
    def __init__(self, allowed=True):
        self.allowed = allowed
        self.received_context = None

    async def can_access_management_reports(self, access_context):
        self.received_context = access_context
        return self.allowed


def _app(identity_provider=None, authorization_provider=None):
    async def create_resources():
        return FakeResources()

    app = create_app(resources_factory=create_resources)
    app.state.identity_provider = identity_provider
    app.state.authorization_provider = authorization_provider
    return app


def test_session_requires_bearer_token():
    with TestClient(_app(FakeIdentityProvider(), FakeAuthorizationProvider())) as client:
        response = client.get("/api/v1/session")

    assert response.status_code == 401


def test_session_fails_closed_when_identity_provider_is_missing():
    with TestClient(_app()) as client:
        response = client.get(
            "/api/v1/session",
            headers={"Authorization": "Bearer any-token"},
        )

    assert response.status_code == 503


def test_session_uses_verified_identity_and_authorization():
    authorization = FakeAuthorizationProvider()

    with TestClient(
        _app(FakeIdentityProvider(), authorization)
    ) as client:
        response = client.get(
            "/api/v1/session",
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 200
    assert response.json() == {
        "user_id": "user-1",
        "company_id": "company-1",
        "permissions": ["management_reports"],
    }
    assert authorization.received_context == AccessContext(
        company_id="company-1",
        user_id="user-1",
    )


def test_session_rejects_user_without_management_permission():
    with TestClient(
        _app(FakeIdentityProvider(), FakeAuthorizationProvider(allowed=False))
    ) as client:
        response = client.get(
            "/api/v1/session",
            headers={"Authorization": "Bearer valid-token"},
        )

    assert response.status_code == 403


def test_session_does_not_trust_invalid_token():
    with TestClient(
        _app(FakeIdentityProvider(), FakeAuthorizationProvider())
    ) as client:
        response = client.get(
            "/api/v1/session",
            headers={"Authorization": "Bearer forged-token"},
        )

    assert response.status_code == 401
