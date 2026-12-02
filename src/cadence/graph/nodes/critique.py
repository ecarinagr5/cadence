"""critique: LLM-as-judge with the fixed rubric.

STUB (milestone 1): always gives top scores. Real version arrives in milestone 3.
"""

from cadence.graph.state import ContentState, Critique, RubricScore


def critique(state: ContentState) -> ContentState:
    top = RubricScore(score=5, reason="Stub score")
    result = Critique(
        pillar_fit=top,
        hook_truthfulness=top,
        grounding=top,
        voice=top,
        format=top,
        usefulness=top,
    )
    return {"critique": result}
