from app.careers import CAREER_TRACKS, OPTION_TAGS, TAG_LABELS
from app.questions import QUESTIONS
from app.services.careers import rank_tracks

def answers(**changes):
    return {f"q{i}": len(q[2]) - 1 for i, q in enumerate(QUESTIONS, 1)} | changes

def test_tags_point_at_real_options():
    for qid, options in OPTION_TAGS.items():
        for index, tags in options.items():
            assert index < len(QUESTIONS[int(qid[1:]) - 1][2])
            assert set(tags) <= set(TAG_LABELS)

def test_three_tracks_each():
    assert all(len(v) == 3 for v in CAREER_TRACKS.values())

def test_interests_change_the_ranking():
    builder = rank_tracks("PCM", answers(q5=0, q8=0, q11=0, q6=0))
    assert builder[0]["track_name"].startswith("Robotics")
    carer = rank_tracks("PCB", answers(q3=0, q6=1, q8=1))
    assert carer[0]["track_name"].startswith("Clinical")
    assert "You chose" in carer[0]["why_this_fits_you"]
