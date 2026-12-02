"""Load markdown files from the knowledge base.

Each file may start with YAML frontmatter that tags it for retrieval:

    ---
    language: es
    audience: devs
    pillar: build_in_public
    ---

All fields are optional. Missing tags stay None ("unknown"), so files exported
from Google Docs work as they are. Invalid tags fail loudly with the file name.

Usage:
    uv run python -m cadence.rag.ingest data/knowledge_sample
"""

import sys
from pathlib import Path

import yaml
from pydantic import ValidationError

from cadence.rag.chunking import chunk_document
from cadence.rag.models import Chunk, DocumentMeta, SourceDocument

FRONTMATTER_DELIMITER = "---"


def split_frontmatter(raw: str) -> tuple[dict, str]:
    """Return (frontmatter dict, body). No frontmatter -> ({}, raw)."""
    lines = raw.splitlines(keepends=True)
    if not lines or lines[0].strip() != FRONTMATTER_DELIMITER:
        return {}, raw
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == FRONTMATTER_DELIMITER:
            header = yaml.safe_load("".join(lines[1:index])) or {}
            return header, "".join(lines[index + 1 :])
    return {}, raw  # opening delimiter without a closing one: treat as plain text


def load_document(path: Path, root: Path) -> SourceDocument:
    header, body = split_frontmatter(path.read_text(encoding="utf-8"))
    source = path.relative_to(root).as_posix()
    try:
        meta = DocumentMeta.model_validate(header)
    except ValidationError as error:
        raise ValueError(f"Invalid frontmatter in {source}: {error}") from error
    return SourceDocument(source=source, text=body, meta=meta)


def load_documents(root: Path) -> list[SourceDocument]:
    """Load every .md file under `root`, sorted by path so runs are reproducible."""
    return [load_document(path, root) for path in sorted(root.rglob("*.md"))]


def ingest(root: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for document in load_documents(root):
        chunks.extend(chunk_document(document))
    return chunks


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/knowledge")
    chunks = ingest(root)
    print(f"{len(chunks)} chunks from {root}\n")
    for chunk in chunks:
        tags = f"{chunk.language or '?'} · {chunk.audience or '?'} · {chunk.pillar or '?'}"
        print(f"{chunk.chunk_id:<40} [{tags}] {len(chunk.text):>5} chars")


if __name__ == "__main__":
    main()
