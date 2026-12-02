"""ideate: propose 3 topic ideas and pick one.

STUB (milestone 1): returns fixed ideas. Real version uses an LLM, trends and past metrics.
"""

from cadence.graph.state import ContentState, Idea


def ideate(state: ContentState) -> ContentState:
    pillar = state["request"].pillar
    ideas = [
        Idea(title=f"Stub idea {n}", angle="Placeholder angle", pillar=pillar) for n in (1, 2, 3)
    ]
    return {"ideas": ideas, "chosen_idea": ideas[0]}
