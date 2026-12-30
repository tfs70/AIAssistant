"""FastAPI application host for the Persis management assistant."""

from contextlib import asynccontextmanager
from typing import Awaitable, Callable

from fastapi import FastAPI

from application.composition_root import (
    ApplicationResources,
    create_application_resources,
)
from api.routes.health import router as health_router
from api.routes.management import router as management_router


ResourcesFactory = Callable[[], Awaitable[ApplicationResources]]


def create_app(
    resources_factory: ResourcesFactory = create_application_resources,
) -> FastAPI:
    """Create the API application and own shared-resource lifecycle."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        resources = await resources_factory()
        app.state.resources = resources
        try:
            yield
        finally:
            app.state.resources = None
            await resources.close()

    app = FastAPI(
        title="Persis Management Assistant API",
        version="0.1.0",
        description="Restricted management reporting API for Persis ERP.",
        lifespan=lifespan,
    )
    app.state.resources = None
    app.state.identity_provider = None
    app.state.authorization_provider = None
    app.state.reporting_service = None
    app.include_router(health_router)
    app.include_router(management_router)
    return app


app = create_app()
