"""Test doubles. Tests never call real APIs."""

import hashlib
import math
from dataclasses import dataclass, field

from cadence.rag.embeddings import Vector


class FakeEmbedder:
    """Deterministic bag-of-words embedder.

    Texts that share words get similar vectors, so retrieval tests behave
    like the real thing, without a network call.
    """

    def __init__(self, dimension: int = 64) -> None:
        self.dimension = dimension

    def embed_documents(self, texts: list[str]) -> list[Vector]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> Vector:
        return self._embed(text)

    def _embed(self, text: str) -> Vector:
        vector = [0.0] * self.dimension
        for word in text.lower().split():
            bucket = int(hashlib.md5(word.encode()).hexdigest(), 16) % self.dimension
            vector[bucket] += 1.0
        norm = math.sqrt(sum(v * v for v in vector)) or 1.0
        return [v / norm for v in vector]


@dataclass
class FakeEmbeddingsResult:
    embeddings: list[Vector]


@dataclass
class FakeVoyageClient:
    """Records every call to `embed` and returns one zero vector per text."""

    calls: list[dict] = field(default_factory=list)

    def embed(self, texts: list[str], **kwargs) -> FakeEmbeddingsResult:
        self.calls.append({"texts": texts, **kwargs})
        dimension = kwargs.get("output_dimension") or 8
        return FakeEmbeddingsResult(embeddings=[[0.0] * dimension for _ in texts])
