import asyncio, logging
from app.agents.graph import build_graph
from app.agents.llm import groq_llm
from app.agents.tools import make_search
from app.config import Settings
from app.questions import QUESTIONS

log = logging.getLogger("app.advisor")

def create_advisor(settings: Settings):
    """Returns the compiled graph, or None when no LLM key is configured."""
    if not settings.groq_api_key.get_secret_value():
        return None
    return build_graph(groq_llm(settings), make_search(settings))

def student_context(req) -> dict:
    """Stream choice and quiz answers as text. No school, city or name."""
    return {
        "mode": req.mode, "planned_stream": req.target_stream,
        "parent_preference": req.parent_preferred_stream, "confidence_1_to_5": req.clarity_before,
        "answers": [{"question": text, "answer": options[req.answers[f"q{i}"]][0]}
                    for i, (_, text, options) in enumerate(QUESTIONS, 1)],
    }

async def advise(graph, report: dict, student: dict | None = None) -> dict | None:
    if graph is None:
        return None
    evidence = {k: report[k] for k in ("scores", "top_stream", "runner_up_stream", "reasons", "watch_outs")}
    evidence["subjects"] = {k: v["subjects"] for k, v in report.get("roadmaps", {}).items()}
    evidence["student"] = student or {}
    try:
        state = await asyncio.wait_for(graph.ainvoke({"evidence": evidence}), timeout=30)
        return state["result"]
    except Exception:
        log.exception("Advisor failed; returning the rule-based report only")
        return None
