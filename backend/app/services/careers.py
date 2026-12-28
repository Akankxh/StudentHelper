from app.careers import CAREER_TRACKS, OPTION_TAGS, TAG_LABELS
from app.questions import QUESTIONS

def _signals(answers: dict[str, int]):
    """(tags, chosen option text) for every answer that says something about interests."""
    for i, (_, _, options) in enumerate(QUESTIONS, 1):
        qid = f"q{i}"
        tags = OPTION_TAGS.get(qid, {}).get(answers[qid])
        if tags:
            yield tags, options[answers[qid]][0]

def rank_tracks(stream: str, answers: dict[str, int]) -> list[dict]:
    signals = list(_signals(answers))
    ranked = []
    for track in CAREER_TRACKS[stream]:
        wanted = set(track["interest_tags"])
        hits = [(len(wanted & set(tags)), tags, text) for tags, text in signals]
        # Share of the most this track could score, so broad tracks get no head start.
        best = sum(max(len(wanted & set(x)) for x in options.values()) for options in OPTION_TAGS.values())
        matched = sorted((h for h in hits if h[0]), key=lambda h: -h[0])
        fit = round(100 * sum(h[0] for h in matched) / best)
        if matched:
            quotes = " and ".join(f"“{h[2]}”" for h in matched[:2])
            themes = " and ".join(TAG_LABELS[x] for x in track["interest_tags"])
            why = f"You chose {quotes}, which links to {themes}."
        else:
            why = "Your answers don’t point here yet. Try the weekend experiment to find out."
        ranked.append({**track, "stream": stream, "fit": fit, "why_this_fits_you": why})
    return sorted(ranked, key=lambda x: -x["fit"])
