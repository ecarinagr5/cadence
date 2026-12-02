import pytest

from cadence.config import Settings
from cadence.rag.embeddings import VoyageEmbedder
from tests.fakes import FakeEmbedder, FakeVoyageClient


def make_embedder() -> tuple[VoyageEmbedder, FakeVoyageClient]:
    client = FakeVoyageClient()
    return VoyageEmbedder(client, model="voyage-test", dimension=16), client


def test_documents_are_embedded_in_batches() -> None:
    embedder, client = make_embedder()

    vectors = embedder.embed_documents([f"chunk {n}" for n in range(300)])

    assert len(vectors) == 300
    assert [len(call["texts"]) for call in client.calls] == [128, 128, 44]


def test_documents_and_queries_use_different_input_types() -> None:
    embedder, client = make_embedder()

    embedder.embed_documents(["a chunk"])
    embedder.embed_query("a question")

    assert [call["input_type"] for call in client.calls] == ["document", "query"]
    assert all(call["model"] == "voyage-test" for call in client.calls)
    assert all(call["output_dimension"] == 16 for call in client.calls)


def test_missing_api_key_gives_a_clear_error() -> None:
    settings = Settings(_env_file=None, voyage_api_key=None)
    with pytest.raises(RuntimeError, match="VOYAGE_API_KEY"):
        VoyageEmbedder.from_settings(settings)


def test_fake_embedder_ranks_similar_text_higher() -> None:
    embedder = FakeEmbedder()
    query = embedder.embed_query("rag con pgvector")
    close = embedder.embed_documents(["guia de rag con pgvector"])[0]
    far = embedder.embed_documents(["receta de pastel de chocolate"])[0]

    def dot(a, b):
        return sum(x * y for x, y in zip(a, b, strict=True))

    assert dot(query, close) > dot(query, far)
