"""write: draft the piece in every requested language, citing chunks.

STUB (milestone 1): builds a fixed draft. Real version uses an LLM with structured output.
"""

from cadence.graph.state import ContentState, ContentVersion, Draft, Slide


def write(state: ContentState) -> ContentState:
    chunk_ids = [chunk.chunk_id for chunk in state["context"]]
    versions = {
        language: ContentVersion(
            slides=[Slide(text=f"Slide {n} ({language})", chunk_ids=chunk_ids) for n in range(7)],
            caption=f"Stub caption ({language})",
        )
        for language in state["request"].languages
    }
    # `revisions` counts drafts written so far; routing uses it as the loop guard.
    return {"draft": Draft(versions=versions), "revisions": state.get("revisions", 0) + 1}
