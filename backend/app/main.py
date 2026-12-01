"""Punto de entrada FastAPI (Clean Architecture + MVC + Zero Hardcoding)."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.presentation.controllers.ai_dashboard_report_controller import (
    ai_router,
    dashboard_router,
    report_router,
)
from app.presentation.controllers.asset_risk_controller import asset_router, risk_router
from app.presentation.controllers.auth_catalog_controller import auth_router, catalog_router
from app.presentation.controllers.iso_controller import iso_router
from app.presentation.controllers.wazuh_controller import wazuh_router
from app.presentation.views.response import ApiResponseView


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url=f"{settings.API_V1_PREFIX}/docs",
        openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["Content-Disposition", "X-Audit-Report-Id"],
    )

    @app.exception_handler(AppException)
    async def app_exception_handler(_: Request, exc: AppException):
        return ApiResponseView.error(
            message=exc.message,
            code=exc.code,
            status_code=exc.status_code,
        )

    @app.get("/health", tags=["Sistema"])
    async def health():
        return ApiResponseView.ok(
            {
                "status": "ok",
                "app": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "env": settings.APP_ENV,
            }
        )

    for router in (
        auth_router,
        catalog_router,
        dashboard_router,
        iso_router,
        asset_router,
        risk_router,
        wazuh_router,
        ai_router,
        report_router,
    ):
        app.include_router(router, prefix=settings.API_V1_PREFIX)

    return app


app = create_app()

