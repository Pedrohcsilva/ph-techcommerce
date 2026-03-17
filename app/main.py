from fastapi import FastAPI
from app.core.config import settings
from app.api.v1 import produtos, auth, carrinho, pedidos


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        debug=settings.debug,
    )

    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(produtos.router, prefix="/api/v1")
    app.include_router(carrinho.router, prefix="/api/v1")
    app.include_router(pedidos.router, prefix="/api/v1")

    @app.get("/", tags=["Health"])
    def health_check():
        return {
            "status": "online",
            "app": settings.app_name,
            "version": settings.app_version,
        }

    return app


app = create_app()