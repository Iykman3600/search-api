from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import get_engine, init_db
from app.dependencies import create_singletons
from app.observability import configure_logging, register_request_logging
from app.routers import answers, clients, documents, health, search


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    create_singletons(app.dependency_overrides)
    yield
    get_engine().dispose()


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title="Search API", version="0.1.0", lifespan=lifespan)
    app.include_router(health.router)
    app.include_router(clients.router)
    app.include_router(documents.router)
    app.include_router(search.router)
    app.include_router(answers.router)
    register_request_logging(app)
    return app


app = create_app()
