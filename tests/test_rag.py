from pathlib import Path

import pytest

from cadence.graph.state import Audience, Language, Pillar
from cadence.rag.chunking import chunk_document, split_long, split_sections
from cadence.rag.ingest import ingest, load_documents, split_frontmatter
from cadence.rag.models import DocumentMeta, SourceDocument

SAMPLE_ROOT = Path(__file__).parent.parent / "data" / "knowledge_sample"


def make_doc(text: str, source: str = "notes/test.md") -> SourceDocument:
    return SourceDocument(source=source, text=text, meta=DocumentMeta(language="es"))


# --- frontmatter --------------------------------------------------------------


def test_frontmatter_is_parsed_and_removed_from_body() -> None:
    header, body = split_frontmatter("---\nlanguage: es\n---\n# Title\nBody\n")
    assert header == {"language": "es"}
    assert body == "# Title\nBody\n"


def test_file_without_frontmatter_is_plain_text() -> None:
    header, body = split_frontmatter("# Title\nBody")
    assert header == {}
    assert body == "# Title\nBody"


def test_invalid_tag_fails_with_file_name(tmp_path: Path) -> None:
    (tmp_path / "bad.md").write_text("---\npillar: marketing\n---\nText")
    with pytest.raises(ValueError, match="bad.md"):
        load_documents(tmp_path)


# --- chunking -----------------------------------------------------------------


def test_sections_keep_their_heading_path() -> None:
    text = "# Stride\nIntro\n## Architecture\nFastAPI\n### Webhooks\nStrava\n## Lessons\nMany"
    paths = [path for path, _ in split_sections(text)]
    assert paths == [
        ["Stride"],
        ["Stride", "Architecture"],
        ["Stride", "Architecture", "Webhooks"],
        ["Stride", "Lessons"],
    ]


def test_hash_inside_code_block_is_not_a_heading() -> None:
    text = "# Setup\n```bash\n# install deps\nuv sync\n```"
    sections = split_sections(text)
    assert len(sections) == 1
    assert "# install deps" in sections[0][1]


def test_long_section_is_split_by_paragraph() -> None:
    body = "\n\n".join(["a" * 500, "b" * 500, "c" * 500])
    pieces = split_long(body, max_chars=1100)
    assert pieces == ["a" * 500 + "\n\n" + "b" * 500, "c" * 500]


def test_chunk_carries_heading_metadata_and_stable_id() -> None:
    chunks = chunk_document(make_doc("# RAG\n## Pasos\nTrocear, indexar, recuperar"))
    assert [c.chunk_id for c in chunks] == ["notes/test.md#0"]
    assert chunks[0].heading == "RAG > Pasos"
    assert chunks[0].text.startswith("RAG > Pasos\n\n")
    assert chunks[0].language is Language.ES


def test_empty_sections_produce_no_chunks() -> None:
    assert chunk_document(make_doc("# Only a title\n\n## Another\n")) == []


# --- end to end on the sample knowledge base -----------------------------------


def test_sample_knowledge_base_ingests_with_tags() -> None:
    chunks = ingest(SAMPLE_ROOT)
    by_source = {c.source for c in chunks}

    assert "projects/cadence.md" in by_source
    assert len({c.chunk_id for c in chunks}) == len(chunks)  # ids are unique

    cadence = next(c for c in chunks if c.source == "projects/cadence.md")
    assert cadence.pillar is Pillar.BUILD_IN_PUBLIC
    assert cadence.audience is Audience.DEVS

    untagged = [c for c in chunks if c.source == "notes/prompt-sin-etiquetas.md"]
    assert untagged and untagged[0].pillar is None
