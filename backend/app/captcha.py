"""Server-side Cloudflare Turnstile check. Tokens work once and expire after a few minutes."""
import logging

import httpx
from fastapi import HTTPException, Request

from app.ratelimit import client_ip

log = logging.getLogger("app.captcha")
URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"

async def require_captcha(request: Request):
    state = request.app.state
    if not state.turnstile_secret:  # local development only; production requires it
        return
    token = request.headers.get("cf-turnstile-response", "")
    if not token or len(token) > 2048:
        raise HTTPException(403, "Complete the security check")
    data = {"secret": state.turnstile_secret, "response": token, "remoteip": client_ip(request, state.hops)}
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            res = await client.post(URL, data=data)
            res.raise_for_status()
            result = res.json()
    except (httpx.HTTPError, ValueError):
        log.exception("Turnstile check failed")
        raise HTTPException(503, "The security check is unavailable. Try again.") from None
    if not result.get("success"):
        log.warning("Turnstile rejected: %s", result.get("error-codes"))
        raise HTTPException(403, "Security check failed")
