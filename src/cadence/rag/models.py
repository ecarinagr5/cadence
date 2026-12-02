"""Data models for the RAG pipeline: documents in, chunks out."""

from pydantic import BaseModel

from cadence.graph.state import Audience, Language, Pillar


class DocumentMeta(BaseModel):
    """Optional tags from a file's YAML frontmatter. Missing tags stay None."""

    language: Language | None = None
    audience: Audience | None = None
    pillar: Pillar | None = None


class SourceDocument(BaseModel):
    source: str  # path relative to the knowledge root, e.g. "projects/stride.md"
    text: str  # body without frontmatter
    meta: DocumentMeta


class Chunk(BaseModel):
    chunk_id: str  # "<source>#<index>", stable while the file does not change
    text: str  # heading path + section text
    source: str
    heading: str  # e.g. "Stride > Architecture"
    language: Language | None = None
    audience: Audience | None = None
    pillar: Pillar | None = None
