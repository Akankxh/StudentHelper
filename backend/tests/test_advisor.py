import asyncio
import pytest
from app.agents.graph import build_graph
from app.agents.guardrails import check
from app.agents.schemas import Draft, Path, Review
from app.agents.tools import is_relevant
from app.services.advisor import advise

REPORT = dict(scores={"PCM": 80, "PCB": 60}, top_stream="PCM", runner_up_stream="PCB", reasons=[], watch_outs=[])

async def search(_):
    return {"links": [], "exam_sources": {}}

def draft(summary="s"):
    abc = ["a", "b", "c"]
    path = Path(exams=[], ai_automates="x", growing_roles="y", summer_plan=abc)
    return Draft(stream="PCM", summary=summary, next_steps=abc, pcm=path, pcb=path, talking_points=abc)

@pytest.mark.parametrize("verdicts,shown,drafts", [([True], True, 1), ([False, True], True, 2), ([False, False], False, 2)])
def test_review_loop(verdicts, shown, drafts):
    queue, made = list(verdicts), []

    async def llm(schema, system, user):
        if schema is Draft:
            made.append(1)
            return draft()
        return Review(approved=queue.pop(0), issues=[])

    result = asyncio.run(advise(build_graph(llm, search), REPORT))
    assert (result is not None, len(made)) == (shown, drafts)

def test_llm_failure_falls_back():
    async def llm(*_):
        raise RuntimeError("down")
    assert asyncio.run(advise(build_graph(llm, search), REPORT)) is None

def test_banned_text_is_never_shown():
    async def llm(schema, system, user):
        return draft("Guaranteed rank 1") if schema is Draft else Review(approved=True, issues=[])
    assert asyncio.run(advise(build_graph(llm, search), REPORT)) is None

@pytest.mark.parametrize("url,title,ok", [
    ("https://www.thehindu.com/a", "JEE Main dates announced", True),
    ("https://evilthehindu.com/a", "JEE Main dates announced", False),
    ("https://www.thehindu.com/a", "Cricket scores", False)])
def test_news_filter(url, title, ok):
    assert is_relevant({"url": url, "title": title}, ("jee",)) is ok

def test_exams_must_come_from_sources():
    d = draft()
    d.pcm = d.pcm.model_copy(update={"exams": ["BITSAT"]})  # pcm and pcb share one object
    source = {"PCM": [{"title": "BITSAT admissions", "text": "", "url": "u"}]}
    assert check(d, ("PCM", "PCB"), source) == []
    assert check(d, ("PCM", "PCB"), {}) != []
