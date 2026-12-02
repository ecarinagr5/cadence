from cadence.graph.routing import route_after_critique, route_after_human
from cadence.graph.state import Critique, HumanDecision, RubricScore


def make_critique(score: int) -> Critique:
    item = RubricScore(score=score, reason="test")
    return Critique(
        pillar_fit=item,
        hook_truthfulness=item,
        grounding=item,
        voice=item,
        format=item,
        usefulness=item,
    )


def test_passing_critique_goes_to_human() -> None:
    state = {"critique": make_critique(5), "revisions": 1}
    assert route_after_critique(state) == "human_review"


def test_failing_critique_goes_back_to_write() -> None:
    state = {"critique": make_critique(2), "revisions": 1}
    assert route_after_critique(state) == "write"


def test_failing_critique_at_max_revisions_goes_to_human() -> None:
    state = {"critique": make_critique(2), "revisions": 3}
    assert route_after_critique(state) == "human_review"


def test_one_low_score_is_enough_to_fail() -> None:
    critique = make_critique(5)
    critique.grounding = RubricScore(score=3, reason="uncited stat")
    assert route_after_critique({"critique": critique, "revisions": 1}) == "write"


def test_human_decisions_route_correctly() -> None:
    assert route_after_human({"human_decision": HumanDecision(action="approved")}) == "publish"
    edit = HumanDecision(action="edit", notes="Shorter hook")
    assert route_after_human({"human_decision": edit}) == "write"
    assert route_after_human({"human_decision": HumanDecision(action="rejected")}) == "end"
