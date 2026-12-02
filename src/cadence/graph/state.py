"""Graph state and the Pydantic models that flow through it.

Design notes:
- The graph state (`ContentState`) is a TypedDict. Each node returns a *partial*
  dict and LangGraph overwrites only those keys (no custom reducers yet).
- The values inside the state are Pydantic models, so LLM output is validated
  at the node boundary, before it ever reaches the state.
- Content rules that the LLM can get wrong (slide count, CTA, Reel length) are
  NOT enforced here. They are scored by the critique node, so a bad draft can
  be revised instead of crashing the run.
"""

from enum import StrEnum
from typing import Literal, TypedDict
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator

MAX_REVISIONS = 3


# --- Brand vocabulary -------------------------------------------------------


class Audience(StrEnum):
    DEVS = "devs"
    NON_TECHNICAL = "non_technical"


class Pillar(StrEnum):
    DEV_TO_AI_ENGINEER = "dev_to_ai_engineer"
    BUILD_IN_PUBLIC = "build_in_public"
    AI_AT_WORK = "ai_at_work"
    AI_WITHOUT_HYPE = "ai_without_hype"


class Language(StrEnum):
    ES = "es"
    EN = "en"


class ContentFormat(StrEnum):
    CAROUSEL = "carousel"
    REEL = "reel"
    TEXT_POST = "text_post"


# Which audiences each pillar speaks to (from the brand plan in CLAUDE.md).
PILLAR_AUDIENCES: dict[Pillar, set[Audience]] = {
    Pillar.DEV_TO_AI_ENGINEER: {Audience.DEVS},
    Pillar.BUILD_IN_PUBLIC: {Audience.DEVS},
    Pillar.AI_AT_WORK: {Audience.NON_TECHNICAL},
    Pillar.AI_WITHOUT_HYPE: {Audience.DEVS, Audience.NON_TECHNICAL},
}


# --- Input ------------------------------------------------------------------


class ContentRequest(BaseModel):
    """What the user asks the graph to produce."""

    audience: Audience
    pillar: Pillar
    format: ContentFormat
    languages: list[Language] = Field(default_factory=lambda: [Language.ES, Language.EN])

    @model_validator(mode="after")
    def pillar_matches_audience(self) -> "ContentRequest":
        if self.audience not in PILLAR_AUDIENCES[self.pillar]:
            raise ValueError(f"Pillar '{self.pillar}' does not target audience '{self.audience}'")
        return self


# --- Node outputs -----------------------------------------------------------


class Idea(BaseModel):
    """A topic proposed by the ideate node."""

    title: str
    angle: str  # why this is interesting for the audience
    pillar: Pillar


class RetrievedChunk(BaseModel):
    """A piece of my knowledge base, returned by the retrieve node."""

    chunk_id: str
    text: str
    source: str  # e.g. "data/knowledge/stride/README.md"
    metadata: dict[str, str] = Field(default_factory=dict)


class Slide(BaseModel):
    text: str
    chunk_ids: list[str] = Field(default_factory=list)  # citations for the claims on this slide


class ContentVersion(BaseModel):
    """One language version of a piece. EN is written natively, not translated."""

    slides: list[Slide] = Field(default_factory=list)
    caption: str
    hashtags: list[str] = Field(default_factory=list)
    reel_script: str | None = None


class Draft(BaseModel):
    """The write node's output. `draft_id` makes publishing idempotent."""

    draft_id: str = Field(default_factory=lambda: uuid4().hex)
    versions: dict[Language, ContentVersion]


class RubricScore(BaseModel):
    score: int = Field(ge=1, le=5)
    reason: str


class Critique(BaseModel):
    """LLM-as-judge result. One explicit field per rubric item."""

    pillar_fit: RubricScore
    hook_truthfulness: RubricScore
    grounding: RubricScore
    voice: RubricScore
    format: RubricScore
    usefulness: RubricScore
    fixes: list[str] = Field(default_factory=list)


class HumanDecision(BaseModel):
    action: Literal["approved", "edit", "rejected"]
    notes: str | None = None

    @model_validator(mode="after")
    def edit_needs_notes(self) -> "HumanDecision":
        if self.action == "edit" and not self.notes:
            raise ValueError("An 'edit' decision must include notes for the writer")
        return self


class PublishResult(BaseModel):
    draft_id: str
    dry_run: bool
    post_id: str | None = None  # None in dry-run


# --- Graph state ------------------------------------------------------------


class ContentState(TypedDict, total=False):
    request: ContentRequest
    ideas: list[Idea]
    chosen_idea: Idea | None
    context: list[RetrievedChunk]
    draft: Draft | None
    critique: Critique | None
    revisions: int  # loop guard, max MAX_REVISIONS
    human_decision: HumanDecision | None
    publish_result: PublishResult | None
