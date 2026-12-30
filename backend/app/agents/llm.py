import logging
import time
from typing import Protocol, TypeVar
from pydantic import BaseModel
from app.config import Settings

T = TypeVar("T", bound=BaseModel)
log = logging.getLogger("app.llm")
COOLDOWN = 60

class LLM(Protocol):
    async def __call__(self, schema: type[T], system: str, user: str) -> T: ...

def with_fallback(primary: LLM, backup: LLM, clock=time.monotonic) -> LLM:
    skip_until = 0.0

    async def call(schema, system, user):
        nonlocal skip_until
        if clock() >= skip_until:  # after a failure, don't waste time on the primary for a while
            try:
                return await primary(schema, system, user)
            except Exception:
                skip_until = clock() + COOLDOWN
                log.warning("Primary model failed; using the backup for %ss", COOLDOWN, exc_info=True)
        try:
            return await backup(schema, system, user)
        except ValueError:  # includes malformed JSON, which smaller models sometimes return
            log.warning("Backup reply was invalid; retrying once")
            return await backup(schema, system, user)
    return call

def _groq_model(settings: Settings, name: str) -> LLM:
    from langchain_groq import ChatGroq
    # No retries: a rate-limited call should move to the backup at once.
    model = ChatGroq(model=name, api_key=settings.groq_api_key, temperature=0.2,
                     timeout=10, max_retries=0, reasoning_effort="low")

    async def call(schema, system, user):
        structured = model.with_structured_output(schema, method="json_schema")
        return await structured.ainvoke([("system", system), ("human", user)])
    return call

def groq_llm(settings: Settings) -> LLM:
    primary = _groq_model(settings, settings.groq_model)
    backup = settings.groq_fallback_model
    if not backup or backup == settings.groq_model:
        return primary
    return with_fallback(primary, _groq_model(settings, backup))
