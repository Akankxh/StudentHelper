from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from app import schemas
from app.api.deps import Repo, require_admin
from app.captcha import require_captcha
from app.questions import QUESTIONS
from app.services.advisor import advise, student_context
from app.services.scoring import score
from app.services.stats import summarise

router = APIRouter(prefix="/api")

@router.get("/questions", response_model=list[schemas.Question])
def list_questions():
    return [{"id": f"q{i}", "block": b, "text": t, "options": [o[0] for o in opts]}
            for i, (b, t, opts) in enumerate(QUESTIONS, 1)]

@router.post("/assess", response_model=schemas.Report, status_code=201, dependencies=[Depends(require_captcha)])
async def create_assessment(req: schemas.AssessRequest, repo: Repo, request: Request):
    try:
        report = score(req)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    doc = req.model_dump(exclude={"answers", "parent_consent"})
    doc |= {k: report[k] for k in ("scores", "top_stream", "runner_up_stream", "watch_outs")}
    doc |= {"clarity_after": None, "pdf_downloaded": False, "whatsapp_shared": False,
            "created_at": datetime.now(timezone.utc)}
    aid = await repo.create(doc)
    state = request.app.state
    ai = None
    if state.advisor and await state.limiter.under_daily_cap("llm", state.llm_daily_cap):
        ai = await advise(state.advisor, report, student_context(req))
    return {"assessment_id": aid, **report, "ai": ai}

@router.patch("/assess/{assessment_id}/feedback", status_code=204)
async def add_feedback(assessment_id: str, feedback: schemas.Feedback, repo: Repo):
    data = feedback.model_dump(exclude_none=True)
    if not data:
        raise HTTPException(422, "No feedback fields provided")
    if not await repo.update(assessment_id, data):
        raise HTTPException(404, "Assessment not found")
    return Response(status_code=204)

@router.delete("/assess/{assessment_id}", status_code=204)
async def delete_assessment(assessment_id: str, repo: Repo):
    # The random id is only known to the browser that took the quiz.
    if not await repo.delete(assessment_id):
        raise HTTPException(404, "Assessment not found")
    return Response(status_code=204)

@router.post("/open", status_code=204)
async def count_open(repo: Repo):
    await repo.count_open()
    return Response(status_code=204)

@router.get("/stats/public", response_model=schemas.PublicStats)
async def public_stats(repo: Repo):
    return {"total_assessed": (await repo.counters()).get("total_assessed", 0)}

@router.get("/admin/stats", response_model=schemas.AdminStats, dependencies=[Depends(require_admin)])
async def admin_stats(repo: Repo):
    return summarise(await repo.all(), (await repo.counters()).get("app_opens", 0))
