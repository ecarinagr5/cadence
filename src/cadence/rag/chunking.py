"""Split documents into chunks by markdown heading, then by paragraph if too long.

Why headings first: a section of my notes is usually one idea, which is also
the unit a carousel slide needs. Paragraphs are the fallback for long sections.
Each chunk carries its heading path so the text still makes sense on its own.
"""

import re

from cadence.rag.models import Chunk, SourceDocument

MAX_CHARS = 1200  # roughly 300 tokens; small enough to cite precisely
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")


def split_sections(text: str) -> list[tuple[list[str], str]]:
    """Return (heading path, body) pairs. Text before the first heading has path []."""
    sections: list[tuple[list[str], str]] = []
    path: list[str] = []
    body: list[str] = []
    in_code_block = False

    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
        match = None if in_code_block else HEADING.match(line)
        if match:
            sections.append((list(path), "\n".join(body)))
            level = len(match.group(1))
            path = path[: level - 1] + [match.group(2)]
            body = []
        else:
            body.append(line)
    sections.append((list(path), "\n".join(body)))
    return [(p, b.strip()) for p, b in sections if b.strip()]


def split_long(body: str, max_chars: int) -> list[str]:
    """Group paragraphs into pieces of at most `max_chars` (a single huge paragraph stays whole)."""
    pieces: list[str] = []
    current = ""
    for paragraph in re.split(r"\n\s*\n", body):
        candidate = f"{current}\n\n{paragraph}" if current else paragraph
        if current and len(candidate) > max_chars:
            pieces.append(current)
            current = paragraph
        else:
            current = candidate
    if current:
        pieces.append(current)
    return pieces


def chunk_document(document: SourceDocument, max_chars: int = MAX_CHARS) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path, body in split_sections(document.text):
        heading = " > ".join(path)
        for piece in split_long(body, max_chars):
            text = f"{heading}\n\n{piece}" if heading else piece
            chunks.append(
                Chunk(
                    chunk_id=f"{document.source}#{len(chunks)}",
                    text=text,
                    source=document.source,
                    heading=heading,
                    language=document.meta.language,
                    audience=document.meta.audience,
                    pillar=document.meta.pillar,
                )
            )
    return chunks
