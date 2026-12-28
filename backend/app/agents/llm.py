from typing import Protocol, TypeVar
from pydantic import BaseModel
from app.config import Settings

T = TypeVar("T", bound=BaseModel)

class LLM(Protocol):
    async def __call__(self, schema: type[T], system: str, user: str) -> T: ...

def groq_llm(settings: Settings) -> LLM:
    from langchain_groq import ChatGroq
    model = ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key, temperature=0.2,
                     timeout=15, max_retries=1, reasoning_effort="low")

    async def call(schema, system, user):
        structured = model.with_structured_output(schema, method="json_schema")
        return await structured.ainvoke([("system", system), ("human", user)])
    return call
