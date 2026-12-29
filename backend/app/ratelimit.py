"""Rate limits shared by every server instance, stored in Redis. IPs are stored only as keyed hashes."""
import hashlib
import hmac
import logging
import time

from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError

log = logging.getLogger("app.ratelimit")
MAX_BODY = 16_384
# (requests, seconds) per IP. Generous, because a school or mobile network can share one IP.
RULES = {"assess": [(30, 60), (300, 3600)], "admin": [(10, 60)], "api": [(300, 60)]}

# GCRA: an atomic sliding limit using Redis's own clock. Returns seconds to wait, or 0.
GCRA = """
local t = redis.call('TIME')
local now = t[1] * 1000 + math.floor(t[2] / 1000)
local limit, period = tonumber(ARGV[1]), tonumber(ARGV[2]) * 1000
local tat = math.max(tonumber(redis.call('GET', KEYS[1]) or now), now) + period / limit
local wait = tat - period - now
if wait > 0 then return math.ceil(wait / 1000) end
redis.call('SET', KEYS[1], tat, 'PX', math.ceil(tat - now))
return 0
"""

def connect(url: str) -> Redis:
    return Redis.from_url(url, socket_timeout=1, socket_connect_timeout=1, health_check_interval=30)

class Limiter:
    def __init__(self, redis, secret: str):
        self.redis, self._secret = redis, secret.encode()

    async def wait_for(self, name: str, ip: str) -> int:
        if self.redis is None:
            return 0
        who = hmac.new(self._secret, ip.encode(), hashlib.sha256).hexdigest()[:32]
        try:
            for limit, period in RULES[name]:
                wait = int(await self.redis.eval(GCRA, 1, f"rl:{name}:{period}:{who}", limit, period))
                if wait:
                    return wait
        except (RedisError, OSError):  # fail open: a Redis outage must not take the quiz down
            log.exception("Redis unavailable; request allowed")
        return 0

    async def under_daily_cap(self, name: str, cap: int) -> bool:
        if self.redis is None:
            return True
        key = f"cap:{name}:{time.strftime('%Y%m%d', time.gmtime())}"
        try:
            async with self.redis.pipeline(transaction=True) as pipe:
                used, _ = await pipe.incr(key).expire(key, 172_800).execute()
            return used <= cap
        except (RedisError, OSError):  # fail closed: protects the AI bill
            log.exception("Redis unavailable; AI advice skipped")
            return False

    async def close(self):
        if self.redis is not None:
            await self.redis.aclose()

def client_ip(request, hops: int) -> str:
    # Only the entries added by our own proxies can be trusted, so count from the right.
    if hops:
        parts = [p.strip() for p in ",".join(request.headers.getlist("x-forwarded-for")).split(",") if p.strip()]
        if len(parts) >= hops:
            return parts[-hops]
    return request.client.host if request.client else "unknown"

def install(app, hops: int):

    @app.middleware("http")
    async def guard(request, call_next):
        path = request.url.path.rstrip("/")
        if not path.startswith("/api") or request.method == "OPTIONS":
            return await call_next(request)
        length = request.headers.get("content-length", "0")
        if "transfer-encoding" in request.headers or not length.isdigit() or int(length) > MAX_BODY:
            return JSONResponse({"detail": "Request too large"}, status_code=413)
        name = ("assess" if request.method == "POST" and path == "/api/assess"
                else "admin" if path.startswith("/api/admin") else "api")
        wait = await request.app.state.limiter.wait_for(name, client_ip(request, hops))
        if wait:
            return JSONResponse({"detail": "Too many requests"}, status_code=429, headers={"Retry-After": str(wait)})
        return await call_next(request)
