"""Embeddings behind a small interface, so the provider can be swapped.

Anything with `embed_documents` and `embed_query` is an Embedder. Tests use a
fake; production uses Voyage AI.
"""

from typing import Protocol

import voyageai

from cadence.config import Settings

Vector = list[float]


class Embedder(Protocol):
    def embed_documents(self, texts: list[str]) -> list[Vector]: ...

    def embed_query(self, text: str) -> Vector: ...


class VoyageEmbedder:
    """Voyage AI embeddings.

    Documents and queries are embedded with a different `input_type`: Voyage adds
    a different instruction to each, which improves retrieval.
    """

    BATCH_SIZE = 128  # API limit is 1,000 texts; ~300-token chunks keep us far below token limits

    def __init__(self, client: voyageai.Client, model: str, dimension: int) -> None:
        self.client = client
        self.model = model
        self.dimension = dimension

    @classmethod
    def from_settings(cls, settings: Settings) -> "VoyageEmbedder":
        if settings.voyage_api_key is None:
            raise RuntimeError("VOYAGE_API_KEY is not set. Add it to your environment or .env")
        client = voyageai.Client(
            api_key=settings.voyage_api_key.get_secret_value(),
            max_retries=3,  # SDK default is 0
        )
        return cls(client, settings.embedding_model, settings.embedding_dimension)

    def embed_documents(self, texts: list[str]) -> list[Vector]:
        vectors: list[Vector] = []
        for start in range(0, len(texts), self.BATCH_SIZE):
            batch = texts[start : start + self.BATCH_SIZE]
            vectors.extend(self._embed(batch, input_type="document"))
        return vectors

    def embed_query(self, text: str) -> Vector:
        return self._embed([text], input_type="query")[0]

    def _embed(self, texts: list[str], input_type: str) -> list[Vector]:
        result = self.client.embed(
            texts,
            model=self.model,
            input_type=input_type,
            output_dimension=self.dimension,
        )
        if len(result.embeddings) != len(texts):
            raise RuntimeError(
                f"Voyage returned {len(result.embeddings)} vectors for {len(texts)} texts"
            )
        return result.embeddings
