from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.admin import router as admin_router
from api.workspace import router as workspace_router
from app.config import settings
from app.database import build_engine, build_session_factory, init_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()
    yield
    app.state.engine.dispose()


def create_app(database_path: Path | None = None) -> FastAPI:
    engine = build_engine(database_path)
    frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )
    app.state.engine = engine
    app.state.session_factory = build_session_factory(engine)

    @app.get(f"{settings.api_prefix}/health", tags=["system"])
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "service": "public-info-relationship-platform",
            "phase": settings.app_phase,
        }

    app.include_router(workspace_router, prefix=settings.api_prefix)
    app.include_router(admin_router, prefix=settings.api_prefix)

    if frontend_dist.exists():
        assets_dir = frontend_dist / "assets"
        index_file = frontend_dist / "index.html"

        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=assets_dir), name="frontend-assets")

        def serve_frontend() -> FileResponse:
            return FileResponse(index_file)

        app.add_api_route("/", serve_frontend, include_in_schema=False)
        app.add_api_route("/workspace", serve_frontend, include_in_schema=False)
        app.add_api_route("/workspace/{full_path:path}", serve_frontend, include_in_schema=False)
        app.add_api_route("/admin", serve_frontend, include_in_schema=False)
        app.add_api_route("/admin/{full_path:path}", serve_frontend, include_in_schema=False)

    return app


app = create_app()
