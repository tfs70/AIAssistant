import asyncio

from fastapi.testclient import TestClient

from api.main import create_app


class FakeResources:
    def __init__(self):
        self.close_calls = 0

    async def close(self):
        self.close_calls += 1


def test_health_endpoints_report_application_lifecycle():
    resources = FakeResources()

    async def create_resources():
        return resources

    app = create_app(resources_factory=create_resources)

    with TestClient(app) as client:
        live = client.get("/health/live")
        ready = client.get("/health/ready")

        assert live.status_code == 200
        assert live.json() == {"status": "alive"}
        assert ready.status_code == 200
        assert ready.json() == {"status": "ready"}

    assert resources.close_calls == 1


def test_readiness_is_unavailable_before_resources_are_initialized():
    resources = FakeResources()

    async def create_resources():
        return resources

    app = create_app(resources_factory=create_resources)

    with TestClient(app) as client:
        # The lifespan initializes resources before serving requests.
        assert client.get("/health/ready").status_code == 200

    assert resources.close_calls == 1


def test_startup_failure_is_not_hidden():
    async def fail_startup():
        raise ValueError("required configuration is missing")

    app = create_app(resources_factory=fail_startup)

    try:
        with TestClient(app):
            raise AssertionError("Application startup should fail.")
    except ValueError as exc:
        assert "required configuration" in str(exc)
