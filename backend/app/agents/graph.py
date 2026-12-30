"""research -> recommend -> review -> (revise once) -> finalize"""
import json, logging
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from app.agents.guardrails import RECOMMEND, REVIEW, check
from app.agents.llm import LLM
from app.agents.schemas import Draft, Review

log = logging.getLogger("app.graph")
MAX_DRAFTS = 2

class State(TypedDict, total=False):
    evidence: dict
    resources: list[dict]
    exam_sources: dict
    draft: Draft
    review: Review
    drafts: int
    result: dict | None

def build_graph(llm: LLM, search, ai_review: bool = True):
    async def research(state: State):
        found = await search(state["evidence"]["top_stream"])
        return {"resources": found["links"], "exam_sources": found["exam_sources"]}

    async def recommend(state: State):
        payload = {"evidence": state["evidence"], "exam_sources": state["exam_sources"]}
        if state.get("review"):
            payload |= {"previous_draft": state["draft"].model_dump(), "fix_these": state["review"].issues}
        return {"draft": await llm(Draft, RECOMMEND, json.dumps(payload)), "drafts": state.get("drafts", 0) + 1}

    async def review(state: State):
        ev, draft = state["evidence"], state["draft"]
        issues = check(draft, (ev["top_stream"], ev["runner_up_stream"]), state["exam_sources"])
        if issues:
            verdict = Review(approved=False, issues=issues)
        elif ai_review:
            verdict = await llm(Review, REVIEW, json.dumps({"evidence": ev, "draft": draft.model_dump()}))
        else:  # the checks in code still apply
            verdict = Review(approved=True, issues=[])
        if not verdict.approved:
            log.warning("Draft rejected: %s", verdict.issues)
        return {"review": verdict}

    def route(state: State):
        return "finalize" if state["review"].approved or state["drafts"] >= MAX_DRAFTS else "recommend"

    def finalize(state: State):
        if not state["review"].approved:  # rejected text is never shown
            return {"result": None}
        d = state["draft"].model_dump()
        d["paths"] = {"PCM": d.pop("pcm"), "PCB": d.pop("pcb")}
        used = [{"source": "Exam info", "title": s["title"], "url": s["url"]}
                for sources in state["exam_sources"].values() for s in sources[:2]]
        links = {r["url"]: r for r in state.get("resources", []) + used}  # drop duplicates
        return {"result": {**d, "resources": list(links.values())}}

    g = StateGraph(State)
    g.add_node("research", research)
    g.add_node("recommend", recommend)
    g.add_node("review_advice", review)
    g.add_node("finalize", finalize)
    g.add_edge(START, "research")
    g.add_edge("research", "recommend")
    g.add_edge("recommend", "review_advice")
    g.add_conditional_edges("review_advice", route, ["recommend", "finalize"])
    g.add_edge("finalize", END)
    return g.compile()
