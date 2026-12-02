import pytest
from pydantic import ValidationError

from cadence.graph.state import (
    Audience,
    ContentFormat,
    ContentRequest,
    ContentVersion,
    Draft,
    HumanDecision,
    Language,
    Pillar,
    RubricScore,
)


def test_request_defaults_to_both_languages() -> None:
    request = ContentRequest(
        audience=Audience.DEVS, pillar=Pillar.BUILD_IN_PUBLIC, format=ContentFormat.CAROUSEL
    )
    assert request.languages == [Language.ES, Language.EN]


def test_request_accepts_plain_strings() -> None:
    # Useful later for the API and for LLM structured output.
    request = ContentRequest(audience="non_technical", pillar="ai_without_hype", format="reel")
    assert request.pillar is Pillar.AI_WITHOUT_HYPE


def test_request_rejects_pillar_for_wrong_audience() -> None:
    with pytest.raises(ValidationError, match="does not target audience"):
        ContentRequest(audience="devs", pillar="ai_at_work", format="carousel")


def test_edit_decision_requires_notes() -> None:
    with pytest.raises(ValidationError, match="must include notes"):
        HumanDecision(action="edit")
    assert HumanDecision(action="edit", notes="Shorter hook").notes == "Shorter hook"


def test_rubric_score_is_between_1_and_5() -> None:
    with pytest.raises(ValidationError):
        RubricScore(score=6, reason="too good")


def test_each_draft_gets_a_unique_id() -> None:
    version = ContentVersion(caption="Hola")
    first = Draft(versions={Language.ES: version})
    second = Draft(versions={Language.ES: version})
    assert first.draft_id != second.draft_id
