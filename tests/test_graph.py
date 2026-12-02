import pytest
from pydantic import ValidationError

from cadence.graph.build import build_graph
from cadence.graph.state import ContentRequest, ContentState, HumanDecision, Language
from tests.test_routing import make_critique

REQUEST = ContentRequest(audience="devs", pillar="build_in_public", format="carousel")


def run(graph, thread_id: str) -> ContentState:
    config = {"configurable": {"thread_id": thread_id}}
    return graph.invoke({"request": REQUEST}, config)


def test_happy_path_reaches_publish_in_dry_run() -> None:
    final = run(build_graph(), "happy")

    assert final["revisions"] == 1
    assert set(final["draft"].versions) == {Language.ES, Language.EN}
    assert final["human_decision"].action == "approved"
    assert final["publish_result"].dry_run is True
    assert final["publish_result"].draft_id == final["draft"].draft_id


def test_loop_guard_stops_after_max_revisions() -> None:
    graph = build_graph(overrides={"critique": lambda state: {"critique": make_critique(1)}})

    final = run(graph, "always-fails")

    assert final["revisions"] == 3  # write ran 3 times, then a human took over
    assert final["human_decision"] is not None


def test_rejected_draft_is_not_published() -> None:
    reject = {"human_review": lambda state: {"human_decision": HumanDecision(action="rejected")}}

    final = run(build_graph(overrides=reject), "rejected")

    assert "publish_result" not in final


def test_checkpointer_keeps_state_per_thread() -> None:
    graph = build_graph()
    run(graph, "thread-a")

    saved = graph.get_state({"configurable": {"thread_id": "thread-a"}})
    empty = graph.get_state({"configurable": {"thread_id": "never-ran"}})

    assert saved.values["publish_result"].dry_run is True
    assert empty.values == {}


def test_checkpoint_types_are_allowlisted(caplog) -> None:
    graph = build_graph()
    run(graph, "allowlist")

    graph.get_state({"configurable": {"thread_id": "allowlist"}})

    assert "unregistered type" not in caplog.text


def test_raw_json_input_is_validated_into_models() -> None:
    # This is how LangGraph Studio and the API send input.
    raw = {"audience": "devs", "pillar": "build_in_public", "format": "carousel"}

    final = build_graph().invoke({"request": raw}, {"configurable": {"thread_id": "raw"}})

    assert isinstance(final["request"], ContentRequest)
    assert final["publish_result"].dry_run is True


def test_invalid_raw_input_fails_before_any_work() -> None:
    raw = {"audience": "devs", "pillar": "ai_at_work", "format": "carousel"}

    with pytest.raises(ValidationError, match="does not target audience"):
        build_graph().invoke({"request": raw}, {"configurable": {"thread_id": "bad"}})
