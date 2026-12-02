"""validate_input: turn raw input into validated models at the graph boundary.

Our CLI passes a ContentRequest, but the LangGraph API and Studio send plain
JSON. A TypedDict state does not coerce or validate anything, so we do it here,
once, and every later node can trust `state["request"]`.
"""

from cadence.graph.state import ContentRequest, ContentState


def validate_input(state: ContentState) -> ContentState:
    # Accepts a dict or an existing ContentRequest; raises ValidationError on bad input.
    return {"request": ContentRequest.model_validate(state["request"]), "revisions": 0}
