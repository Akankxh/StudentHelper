import logging
from contextlib import asynccontextmanager
import asyncpg
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app import ratelimit
from app.api.routes import router
from app.config import get_settings
from app.services.advisor import create_advisor
from app.repository import PostgresRepository, MemoryRepository

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("app")

def create_app() -> FastAPI:
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        dsn = settings.database_url.get_secret_value()
        app.state.repo = await PostgresRepository.connect(dsn, settings.db_ssl) if dsn else MemoryRepository()
        app.state.advisor = create_advisor(settings)
        log.info("Storage: %s", type(app.state.repo).__name__)
        yield
        await app.state.repo.close()
        await app.state.limiter.close()

    app = FastAPI(title="Stream Selection in the Age of AI", version="1.0.0", lifespan=lifespan)
    url = settings.redis_url.get_secret_value()
    if not url:
        log.warning("REDIS_URL not set: rate limiting is OFF")
    app.state.limiter = ratelimit.Limiter(ratelimit.connect(url) if url else None, settings.admin_key.get_secret_value() or "dev")
    app.state.llm_daily_cap = settings.llm_daily_cap
    app.state.turnstile_secret = settings.turnstile_secret_key.get_secret_value()
    hops = settings.trusted_proxy_hops
    app.state.hops = int(settings.is_production) if hops is None else hops
    ratelimit.install(app, app.state.hops)
    app.add_middleware(  # added last so CORS headers are also on 429 responses
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.allowed_origins.split(",")],
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "X-Admin-Key", "CF-Turnstile-Response"],
    )
    app.include_router(router)

    async def database_down(request, exc):
        log.error("Database error on %s", request.url.path, exc_info=exc)
        return JSONResponse({"detail": "The service is busy. Please try again."}, status_code=503)

    for error in (asyncpg.PostgresError, asyncpg.InterfaceError, OSError, TimeoutError):
        app.add_exception_handler(error, database_down)

    @app.get("/health/ready", include_in_schema=False)
    async def ready():
        await app.state.repo.ping()
        return {"status": "ok"}

    @app.get("/health", include_in_schema=False)
    def health():
        return {"status": "ok"}

    return app

app = create_app()
