from app.questions import QUESTIONS, STREAMS, BLOCK_WEIGHTS, ROADMAPS
from app.services.careers import rank_tracks

def validate(answers):
    for i, (_, _, opts) in enumerate(QUESTIONS, 1):
        a = answers.get(f"q{i}")
        if a is None or not 0 <= a < len(opts):
            raise ValueError(f"q{i} is missing or invalid")

def score(req):
    validate(req.answers)
    got = {b: [0]*len(STREAMS) for b in BLOCK_WEIGHTS}
    best = {b: [0]*len(STREAMS) for b in BLOCK_WEIGHTS}
    for i, (block, _, opts) in enumerate(QUESTIONS, 1):
        for s in range(len(STREAMS)):
            got[block][s] += opts[req.answers[f"q{i}"]][1][s]
            best[block][s] += max(x[1][s] for x in opts)
    scores = {name: round(100*sum(w*got[b][s]/best[b][s] for b, w in BLOCK_WEIGHTS.items()))
              for s, name in enumerate(STREAMS)}
    top, runner = sorted(scores, key=scores.get, reverse=True)[:2]
    ti = STREAMS.index(top)
    picked = [opts[req.answers[f"q{i}"]] for i, (_, _, opts) in enumerate(QUESTIONS, 1)]
    reasons = [p[2] for p in sorted(picked, key=lambda p: -p[1][ti]) if p[2] and p[1][ti]][:3]

    focus = req.target_stream if req.mode == "decided" and req.target_stream else top
    warns = []
    if focus == "PCM" and req.answers["q1"] == 2:
        warns.append("Maths foundation: strengthen algebra and trigonometry before Class 11.")
    if req.answers["q7"] == 2:
        warns.append("Class 11 gets much harder. Plan who you'll ask for help after a tough test.")
    if scores[top] < 40:
        warns.append("Neither PCM nor PCB stands out. Explore other streams before choosing science.")
    elif scores[top] - scores[runner] < 10:
        warns.append("PCM and PCB are too close to call. Try more sample lessons in both.")
    if focus != top and scores[top] - scores[focus] >= 10:
        warns.append(f"Your answers lean to {top} more than your planned {focus}.")

    parent = req.parent_preferred_stream
    talk = []
    if parent:
        talk = [f"Ask: what draws you to {parent} for me?",
                f"Share: my answers point to {top}, for these reasons.",
                "Agree on one summer experiment to test both before deciding."]
    close = scores[top] - scores[runner] < 10
    return dict(career_tracks=rank_tracks(top, req.answers),
                adjacent_tracks=rank_tracks(runner, req.answers) if close else [],
                scores=scores, top_stream=top, runner_up_stream=runner, reasons=reasons,
                watch_outs=warns, roadmaps={k: ROADMAPS[k] for k in (top, runner)},
                alignment=dict(parent=parent, matches=parent == top if parent else None, talking_points=talk),
                note="Fit scores are a guide from a short quiz, not a validated aptitude test. Check subject availability and eligibility with your school and target colleges.")
