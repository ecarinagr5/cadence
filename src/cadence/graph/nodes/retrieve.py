"""retrieve: RAG over my knowledge base.

STUB (milestone 1): returns one fixed chunk. Real version arrives in milestone 2.
"""

from cadence.graph.state import ContentState, RetrievedChunk


def retrieve(state: ContentState) -> ContentState:
    chunk = RetrievedChunk(
        chunk_id="stub-0",
        text="Placeholder knowledge chunk.",
        source="data/knowledge/stub.md",
    )
    return {"context": [chunk]}
