import math

from app.questions import DIFFICULTY, KINDS, QUESTIONS, ROADMAPS, STREAMS
from app.services.careers import rank_tracks

def validate(answers):
    for i, (_, _, opts) in enumerate(QUESTIONS, 1):
        a = answers.get(f"q{i}")
        if a is None or not 0 <= a < len(opts):
            raise ValueError(f"q{i} is missing or invalid")

DOMAINS = {"quant": "maths", "phys": "physics", "bio": "biology", "logic": "scientific logic"}
ABILITY = {"PCM": {"quant": .55, "phys": .35, "logic": .10}, "PCB": {"bio": .65, "quant": .10, "phys": .10, "logic": .15}}
HABITS = {"PCM": ("maths", "grit"), "PCB": ("theory", "grit")}
INTEREST_SHARE, ABILITY_SHARE, HABIT_SHARE = .65, .25, .10  # interest leads: guesses must not overturn a clear preference
SLOPE, GUESS, INTEREST_ERROR = 1.4, .25, .10
GRID = [i / 10 for i in range(-40, 41)]

def estimate(responses):
    """Bayesian 3-parameter IRT estimate from [(correct, difficulty)].
    Returns (percentile 0-1 against an assumed average student, variance)."""
    weights = [math.exp(-t * t / 2) for t in GRID]  # prior: most students are near average
    for correct, difficulty in responses:
        for k, t in enumerate(GRID):
            p = GUESS + (1 - GUESS) / (1 + math.exp(-SLOPE * (t - difficulty)))
            weights[k] *= p if correct else 1 - p
    total = sum(weights)
    values = [.5 * (1 + math.erf(t / math.sqrt(2))) for t in GRID]
    mean = sum(w * v for w, v in zip(weights, values)) / total
    return mean, sum(w * (v - mean) ** 2 for w, v in zip(weights, values)) / total

def profile(answers):
    """(share of points per interest/habit kind, ability per domain, correct counts)."""
    got, best, tasks = {}, {}, {}
    for i, (kind, (_, _, opts)) in enumerate(zip(KINDS, QUESTIONS)):
        points = opts[answers[f"q{i + 1}"]][1]
        if kind in DOMAINS:
            tasks.setdefault(kind, []).append((bool(points), DIFFICULTY[i]))
        else:
            got[kind] = got.get(kind, 0) + points
            best[kind] = best.get(kind, 0) + max(o[1] for o in opts)
    return ({k: got[k] / best[k] for k in got}, {k: estimate(v) for k, v in tasks.items()},
            {k: (sum(c for c, _ in v), len(v)) for k, v in tasks.items()})

def score(req):
    validate(req.answers)
    p, ability, solved = profile(req.answers)
    skill = {s: sum(w * ability[d][0] for d, w in ABILITY[s].items()) for s in STREAMS}
    fit = {s: INTEREST_SHARE * p[s.lower()] + ABILITY_SHARE * skill[s]
              + HABIT_SHARE * sum(p[h] for h in HABITS[s]) / 2 for s in STREAMS}
    scores = {s: round(100 * fit[s]) for s in STREAMS}
    top, runner = sorted(STREAMS, key=fit.get, reverse=True)[:2]
    # How sure are we that the top stream really is ahead, given so few questions?
    variance = 2 * (INTEREST_SHARE * INTEREST_ERROR) ** 2 + ABILITY_SHARE ** 2 * sum(
        (ABILITY["PCM"].get(d, 0) - ABILITY["PCB"].get(d, 0)) ** 2 * ability[d][1] for d in DOMAINS)
    close = .5 * (1 + math.erf((fit[top] - fit[runner]) / math.sqrt(2 * variance))) < .75

    liked = sorted(((req.answers[f"q{i}"], QUESTIONS[i - 1][1].split(": ", 1)[1].rstrip("?"))
                    for i, kind in enumerate(KINDS, 1) if kind == top.lower() and req.answers[f"q{i}"] >= 4),
                   key=lambda x: -x[0])
    reasons = [f"You’d enjoy {activity}." for _, activity in liked[:2]]
    for domain in ABILITY[top]:
        right, asked = solved[domain]
        if right / asked >= .66:
            reasons.append(f"You solved {right} of {asked} {DOMAINS[domain]} questions.")

    focus = req.target_stream if req.mode == "decided" and req.target_stream else top
    ratings = {req.answers[f"q{i}"] for i, k in enumerate(KINDS, 1) if k in ("pcm", "pcb", "other")}
    warns = []
    if len(ratings) == 1:
        warns.append("You rated every activity the same, so this result is weak. Retake it and compare the activities.")
    if max(p["pcm"], p["pcb"]) < .4:
        warns.append("Neither PCM nor PCB matches your interests strongly. Look at commerce and humanities too.")
    elif p["other"] >= .66 and p["other"] >= max(p["pcm"], p["pcb"]):
        warns.append("You also show strong interest outside these two streams. Explore commerce and humanities before choosing.")
    if close:
        warns.append("PCM and PCB are too close to call. Try a sample lesson and a small project in each.")
    if p[focus.lower()] >= .66 and skill[focus] < .35:
        warns.append(f"You’re keen on {focus} but found its reasoning questions hard. Try Class 11 sample lessons first.")
    if focus == "PCM" and p["maths"] <= .34:
        warns.append("Maths foundation: strengthen algebra and trigonometry before Class 11.")
    if focus == "PCB" and p["maths"] <= .34:
        warns.append("NEET includes Physics numericals, so build your maths confidence early.")
    if focus == "PCB" and p["theory"] <= .34:
        warns.append("Biology has a lot to remember. Practise diagrams and regular revision.")
    if p["grit"] <= .5:
        warns.append("Classes 11–12 get much harder. Plan your study time and who you’ll ask for help.")
    if focus != top and scores[top] - scores[focus] >= 10:
        warns.append(f"Your answers lean to {top} more than your planned {focus}.")

    parent = req.parent_preferred_stream
    talk = []
    if parent:
        talk = [f"Ask: what draws you to {parent} for me?",
                f"Share: my answers point to {top}, for these reasons.",
                "Agree on one summer experiment to test both before deciding."]
    return dict(close=close, career_tracks=rank_tracks(top, req.answers),
                adjacent_tracks=rank_tracks(runner, req.answers) if close else [],
                scores=scores, top_stream=top, runner_up_stream=runner, reasons=reasons,
                watch_outs=warns, roadmaps={k: ROADMAPS[k] for k in (top, runner)},
                alignment=dict(parent=parent, matches=parent == top if parent else None, talking_points=talk),
                note="Fit scores are a guide from a short quiz, not a validated aptitude test. Check subject availability and eligibility with your school and target colleges.")
