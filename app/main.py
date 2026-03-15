from fastapi import FastAPI
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        debug=settings.debug,
    )

    @app.get("/", tags=["Health"])
    def health_check():
        return {
            "status": "online",
            "app": settings.app_name,
            "version": settings.app_version,
        }

    return app


app = create_app()