from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import get_engine, init_db
from app.routers import health


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    yield
    get_engine().dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="Search API", version="0.1.0", lifespan=lifespan)
    app.include_router(health.router)
    return app


app = create_app()
