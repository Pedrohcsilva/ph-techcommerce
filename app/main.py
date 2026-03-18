import logging
from fastapi import FastAPI
from app.core.config import settings
from app.api.v1 import produtos, auth, carrinho, pedidos

# configura o logging para toda a aplicação
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)

# suprime logs internos do pika para deixar só os logs do publisher
logging.getLogger("pika").setLevel(logging.WARNING)
logging.getLogger("pika.adapters").setLevel(logging.WARNING)
logging.getLogger("pika.connection").setLevel(logging.WARNING)
logging.getLogger("pika.channel").setLevel(logging.WARNING)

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