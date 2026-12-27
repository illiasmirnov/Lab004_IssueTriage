from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse

from .database import storage
from .routes import router
from .services import Problem


def create_app(
    db_path="tracker.db", provider_factory=None, algorithm=None, observer=None
):
    @asynccontextmanager
    async def lifespan(app):
        engine, app.state.sessions = storage(db_path)
        try:
            yield
        finally:
            engine.dispose()

    api = FastAPI(title="Mini Issue Tracker", lifespan=lifespan)

    from os import getenv

    from .provider import configured

    api.state.algorithm = algorithm or getenv("TRIAGE_MODE", "base")
    if api.state.algorithm not in ("base", "agent"):
        raise ValueError("TRIAGE_MODE must be base or agent")
    api.state.provider_factory = provider_factory or configured(
        getenv("TRIAGE_PROVIDER", "disabled"), api.state.algorithm
    )
    api.state.observer = observer

    @api.get("/health")
    def health():
        return {"status": "ok"}

    @api.get("/", include_in_schema=False)
    def console():
        return FileResponse(Path(__file__).with_name("console.html"))

    api.include_router(router)

    @api.exception_handler(Problem)
    async def problem(request, exc):
        return JSONResponse({"detail": exc.message}, status_code=exc.code)

    return api


app = create_app()
