# Cadence — AI Content Studio (LangGraph)

## What this is

Cadence is a multi-agent system built with **LangGraph** that turns my real experience as an AI engineer into Instagram content (carousels, captions, Reel scripts) in **Spanish and English**.

It is two things at once:
1. **A portfolio project** that shows production-grade agent engineering: graph state, cycles, conditional routing, human-in-the-loop, persistence, RAG, evaluation and observability.
2. **A tool I actually use every week** for my AI content brand.

Author: Carina González Ruiz, Lead AI Engineer, Google Developer Expert.

## How to work with me

- Explain concepts **in Spanish**, step by step and simply, as a mentor. Write **code, comments, commit messages and docs in English**.
- Work in **small steps**: one node or feature at a time, with a test, then stop so I can understand it before moving on.
- When you make a design decision, say **why** and name the **trade-off** in one or two lines. I use this project to prepare for senior AI-engineering interviews.
- Prefer clear, boring code over clever code. No magic.
- Check the current LangGraph docs before using an API. The library changes fast.

## Brand and marketing plan

The account is **Carina con IA** (@carinaconia). Promise: *AI explained by someone who builds it in production, in Spanish, without hype.* Instagram is in Spanish; English versions go to LinkedIn, Medium and the blog.

Two audiences (starting mix 60 / 40, adjusted by saves after two months):
- **Devs (60%)**: "Te ayudo a programar con IA", moving from software engineer to AI engineer.
- **Non-technical professionals (40%)** who want to use AI more in their work.

Four content pillars. Every post belongs to exactly one; an idea that fits none is dropped:

| Pillar | Topics | Audience |
|---|---|---|
| `dev_to_ai_engineer` | Learning path, concepts (RAG, agents, evals), AI interviews | Devs |
| `build_in_public` | Stride and Cadence progress, bugs, design decisions | Devs |
| `ai_at_work` | Prompts that work, before/after, no-code workflows | Non-technical |
| `ai_without_hype` | Myths, news explained, technical opinion | Both |

Weekly calendar (one graph run per week produces these 3 drafts):

| Day | Format | Pillars | Goal |
|---|---|---|---|
| Tuesday | Carousel, 7–10 slides | `dev_to_ai_engineer` or `ai_at_work` | Saves |
| Thursday | Reel script, 30–45 s, talking to camera | `ai_without_hype` or `build_in_public` | Reach |
| Saturday | Carousel or text post | `build_in_public` | Trust, comments |

Success metrics (read by the metrics node): saves per post, shares per post, Reel 3-second retention, profile visits per new follower, new email subscribers. Never optimize for likes or follower count alone.

The bio and profile never name my employer.

## Content rules
- Every post is grounded in **my material** (retrieved via RAG). No generic filler.
- **Never invent statistics, studies, quotes or results.** If a fact has no source, drop it or phrase it as my own experience.
- The hook must be **true** to the content. No clickbait.
- Carousel: **7–10 slides**, one idea per slide, a strong cover, the last slide has a save/follow CTA.
- Each piece is produced in **ES and EN**. The English version is written natively, not translated word by word.
- Tone: clear, warm, direct, practical. Like a senior engineer explaining to a friend.

## Architecture

```
START
  └─> validate_input ──> ideate ──> retrieve ──> write ──> critique ──┬─(fails, revisions < 3)──> write
                                                                     ├─(fails, revisions = 3)──> human_review
                                                                     └─(passes)───────────────> human_review
human_review (interrupt) ──┬─(approved)──> publish ──> END
                           ├─(edit)──────> write
                           └─(rejected)──> END
```

Nodes:
- **validate_input**: coerces raw JSON input (API, Studio) into Pydantic models; bad input fails here, before any LLM call.
- **ideate**: proposes 3 topic ideas for the requested audience/pillar, using recent trends and my past post metrics. Picks one (or I pick it).
- **retrieve**: RAG over my knowledge base (notes, project READMEs, past posts). Returns chunks with metadata and sources.
- **write**: drafts the carousel slides, caption, hashtags and an optional Reel script, citing which chunks each claim comes from.
- **critique**: LLM-as-judge with a fixed rubric. Returns a structured score per item and concrete fixes:
  1. **Pillar fit**: belongs to exactly one pillar and speaks to its audience.
  2. **Hook truthfulness**: the hook is delivered by the content, no clickbait.
  3. **Grounding**: every fact cites a retrieved chunk; no invented stats or quotes.
  4. **Voice**: clear, warm, direct, practical; no corporate filler.
  5. **Format**: 7–10 slides, one idea per slide, CTA on the last slide; Reel ≤ 45 s.
  6. **Usefulness**: someone would save it to come back to it.
- **human_review**: `interrupt()` pauses the graph; I approve, edit or reject. Resume with `Command(resume=...)`.
- **publish**: schedules or publishes through the Instagram Graph API (professional account). Dry-run mode by default.

Later: a **metrics** job reads saves/shares/reach per post and writes them back to the knowledge base, so `ideate` learns what works.

## State (draft)

```python
class ContentState(TypedDict):
    request: ContentRequest            # audience, pillar, language(s), format
    ideas: list[Idea]
    chosen_idea: Idea | None
    context: list[RetrievedChunk]      # text + source + metadata
    draft: Draft | None                # slides, caption, hashtags, reel_script, citations
    critique: Critique | None          # scores per rubric item + fixes
    revisions: int                     # loop guard, max 3
    human_decision: HumanDecision | None  # approved | edit (with notes) | rejected
    publish_result: PublishResult | None
```

All structured outputs are **Pydantic models**. Validate LLM output; never trust raw text.

## Tech stack

- Python 3.12, `uv` for dependencies, `ruff` for lint/format, `pytest` for tests
- **LangGraph** for orchestration; LangChain only where it helps (model wrappers, tools, loaders, splitters)
- **Claude** via `langchain-anthropic` (model name in config, never hard-coded)
- Embeddings behind an interface (start with one provider; swappable)
- Vector store: **pgvector** on Postgres (Chroma is fine for the first local version)
- Checkpointer: in-memory for dev, **Postgres checkpointer** for persistence
- **FastAPI** thin layer: start a run, stream progress (SSE), resume after human review
- **LangSmith** tracing (optional, via env vars)
- Config through environment variables (`.env`, never committed)

## Repo layout (target)

```
cadence/
  src/cadence/
    graph/            # state.py, nodes/*.py, build.py (StateGraph wiring), routing.py
    rag/              # ingest.py, chunking.py, retriever.py, embeddings.py
    integrations/     # instagram.py, trends.py
    evals/            # rubric.py, golden_set/, run_evals.py
    api/              # FastAPI app: POST /runs, GET /runs/{id}/stream, POST /runs/{id}/resume
    config.py
  data/knowledge/     # my notes, project READMEs, past posts (markdown)
  tests/
  CLAUDE.md
  README.md
```

## Engineering rules

- Every node is a **pure-ish function**: `(state) -> partial state update`. Easy to unit test with a fake LLM.
- Tests never call real APIs. Use fakes for the LLM, embeddings and Instagram.
- **Loop guard**: the write/critique cycle stops at 3 revisions and goes to a human.
- **Idempotent publishing**: each draft has an id; publishing the same draft twice must not create two posts.
- Instagram publishing runs in **dry-run** unless `INSTAGRAM_PUBLISH=true`.
- Log every run with a run id; keep an audit trail of human decisions.
- Secrets only from environment variables.

## Milestones

1. **Skeleton**: state, graph with stub nodes, in-memory checkpointer, one passing test.
2. **RAG**: ingest `data/knowledge/`, chunk with metadata (language, audience, pillar, source), retrieve with sources.
3. **Write + critique loop** with structured outputs and the revision guard.
4. **Human-in-the-loop**: `interrupt` + resume, tested.
5. **FastAPI layer** with SSE streaming and resume endpoint.
6. **Evals**: rubric + small golden set; report scores per run.
7. **Instagram publishing** (dry-run first), then the metrics feedback loop.
8. **Polish for portfolio**: README with architecture diagram, demo GIF, design trade-offs.

## Related

- **Stride** (separate repo): FastAPI + RAG running coach with Strava webhooks. Building Stride is source material for Cadence posts.
