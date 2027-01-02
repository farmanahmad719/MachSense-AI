"""Single-worker local research application."""

from contextlib import asynccontextmanager
import json, logging, time, uuid
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from api.core.config import Settings
from api.core.exceptions import Problem
from api.routes.inference import router
from api.schemas import Error, Observation
from api.services.inference import Inference

logger = logging.getLogger("machsense.api")
logger.propagate = False
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())


def error(request, status, code, fields=None):
    request.state.error = code
    return JSONResponse(
        Error(
            code=code, request_id=request.state.request_id, fields=fields or []
        ).model_dump(),
        status_code=status,
    )


async def limit(request, settings):
    if request.method != "POST":
        return
    if (
        request.headers.get("content-type", "").split(";")[0].strip().lower()
        != "application/json"
    ):
        raise Problem(415, "json_required")
    size = request.headers.get("content-length")
    if size and (
        not size.isdecimal() or len(size) > 10 or int(size) > settings.max_bytes
    ):
        raise Problem(413, "request_limit")
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > settings.max_bytes:
            raise Problem(413, "request_limit")
        data.extend(chunk)
    # Replay only the bounded body to FastAPI's typed parser.
    request._body = bytes(data)
    try:

        def unique(pairs):
            obj = dict(pairs)
            if len(obj) != len(pairs):
                raise ValueError("duplicate key")
            return obj

        parsed = json.loads(data, object_pairs_hook=unique)
        if isinstance(parsed, list) and len(parsed) > settings.max_batch:
            raise Problem(413, "batch_limit")
    except (ValueError, RecursionError):
        raise Problem(422, "invalid_json")


def create_app(settings=None):
    config = settings or Settings()
    logger.setLevel(config.log_level)

    @asynccontextmanager
    async def lifespan(app):
        app.state.service = None
        app.state.db = None
        try:
            if config.sql_enabled:
                from database.connection import Database

                app.state.db = Database(config)
            app.state.service = Inference(config, app.state.db)
            app.state.reason = None
        except Problem as e:
            app.state.reason = e.code
        except Exception:
            app.state.reason = "model_initialization_failed"
        if app.state.reason:
            logger.error(json.dumps(dict(event="startup", reason=app.state.reason)))
        try:
            yield
        finally:
            app.state.service = None
            app.state.reason = "stopped"
            if app.state.db is not None:
                app.state.db.close()

    app = FastAPI(
        title=config.app_name,
        version=config.version,
        lifespan=lifespan,
        description="Local synthetic telemetry research. Uncalibrated rankings and advisory alerts only. State is volatile and single-worker.",
        redoc_url=None,
    )
    app.include_router(router)
    if config.sql_enabled:
        from api.routes.database import router as database_router

        app.description = "Local SQL Server synthetic research. Register assets before ingestion. Advisory outputs only."
        app.include_router(database_router)

    @app.exception_handler(Problem)
    async def problem(request, exc):
        return error(request, exc.status, exc.code)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        fields = sorted(
            {
                str(part)
                for err in exc.errors()
                for part in err["loc"]
                if part in Observation.model_fields or part == "explain"
            }
        )
        return error(request, 422, "invalid_request", fields)

    @app.middleware("http")
    async def audit(request: Request, call_next):
        start = time.perf_counter()
        state = request.state
        state.request_id = uuid.uuid4().hex
        try:
            if (
                request.method == "POST"
                and request.url.path.startswith("/api/v1/inference")
                and request.app.state.service is None
            ):
                raise Problem(503, request.app.state.reason)
            await limit(request, config)
            response = await call_next(request)
        except Problem as e:
            response = error(request, e.status, e.code)
        except Exception:
            response = error(request, 500, "internal_error")
        response.headers["X-Request-ID"] = state.request_id
        response.headers["Cache-Control"] = "no-store"
        logger.log(
            logging.INFO if response.status_code < 400 else logging.WARNING,
            json.dumps(
                dict(
                    request_id=state.request_id,
                    route=getattr(request.scope.get("route"), "path", None),
                    status=response.status_code,
                    ms=round(1000 * (time.perf_counter() - start), 3),
                    assets=getattr(state, "assets", []),
                    versions=getattr(state, "versions", {}),
                    available=getattr(state, "available", None),
                    error=getattr(state, "error", None),
                )
            ),
        )
        return response

    if config.origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=config.origins,
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type"],
            expose_headers=["X-Request-ID"],
        )
    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    settings = Settings()
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        workers=1,
        access_log=False,
        log_level=settings.log_level.lower(),
    )
