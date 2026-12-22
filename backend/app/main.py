import json
import logging
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from time import monotonic
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from app.config import Settings
from app.db import database
from app.errors import Problem, problem_response
from app.identity.oidc import OidcProvider
from app.identity.routes import router
from app.materials.routes import router as materials

log = logging.getLogger("uvicorn.error")


def create_app(config: Settings | None = None):
    settings = config or Settings()
    engine, sessions = database(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(title="MyTeacher AI", version="1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.sessions = sessions
    app.state.oidc = OidcProvider(settings)
    app.include_router(router)
    app.include_router(materials)
    app.add_exception_handler(Problem, problem_response)
    attempts = defaultdict(deque)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, error):
        return problem_response(
            request, Problem(422, "validation_failed", "Check the supplied fields.", "correct_input")
        )

    @app.exception_handler(HTTPException)
    async def missing(request: Request, error):
        return problem_response(
            request, Problem(error.status_code, "invalid_request", "Request unavailable.")
        )

    @app.middleware("http")
    async def protect(request: Request, call_next):
        request.state.request_id = str(uuid4())
        try:
            if request.url.path == "/api/v1/auth/transactions" and request.method == "POST":
                now = monotonic()
                if len(attempts) > 4096:
                    for host in list(attempts):
                        if attempts[host][-1] <= now - 60:
                            del attempts[host]
                bucket = attempts[request.client.host if request.client else "unknown"]
                while bucket and bucket[0] <= now - 60:
                    bucket.popleft()
                if len(bucket) >= settings.auth_requests_per_minute:
                    raise Problem(429, "rate_limited", "Please wait a minute.", "wait", True)
                bucket.append(now)
            response = await call_next(request)
        except Problem as error:
            response = problem_response(request, error)
        except SQLAlchemyError:
            response = problem_response(
                request, Problem(503, "service_unavailable", "Database unavailable.", "wait", True)
            )
        except Exception as error:
            log.error(json.dumps(dict(request_id=request.state.request_id, error=type(error).__name__)))
            response = problem_response(
                request, Problem(500, "internal_error", "Request could not be completed.")
            )
        response.headers.update(
            {
                "X-Request-ID": request.state.request_id,
                "Cache-Control": "no-store",
                "Referrer-Policy": "no-referrer",
                "X-Content-Type-Options": "nosniff",
            }
        )
        log.info(
            json.dumps(
                dict(
                    request_id=request.state.request_id,
                    route=getattr(request.scope.get("route"), "path", None),
                    status=response.status_code,
                )
            )
        )
        return response

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH","DELETE"],
        allow_headers=["Content-Type", "If-Match", "Idempotency-Key", "X-CSRF-Token"],
        expose_headers=["ETag", "X-Request-ID"],
    )

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/ready")
    def ready():
        with engine.connect() as conn:
            if conn.scalar(text("SELECT version_num FROM alembic_version")) != "0006_fence_order":
                raise Problem(503, "schema_unavailable", "Database migration required.")
            conn.execute(text("SELECT 1 FROM identity.sessions, identity.preferences LIMIT 0"))
        return {"status": "ready"}

    return app
