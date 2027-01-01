from app.careers import CAREER_TRACKS, OPTION_TAGS, TAG_LABELS
from app.questions import QUESTIONS
from app.services.careers import rank_tracks

def answers(**changes):
    return {f"q{i}": 0 for i in range(1, len(QUESTIONS) + 1)} | changes

def test_tags_point_at_real_options():
    for qid, options in OPTION_TAGS.items():
        for index, tags in options.items():
            assert index < len(QUESTIONS[int(qid[1:]) - 1][2])
            assert set(tags) <= set(TAG_LABELS)

def test_three_tracks_each():
    assert all(len(v) == 3 for v in CAREER_TRACKS.values())

def test_interests_change_the_ranking():
    builder = rank_tracks("PCM", answers(q1=6, q8=6))
    assert builder[0]["track_name"].startswith("Robotics")
    carer = rank_tracks("PCB", answers(q2=6, q4=6))
    assert carer[0]["track_name"].startswith("Clinical")
    assert "You’d enjoy" in carer[0]["why_this_fits_you"]
