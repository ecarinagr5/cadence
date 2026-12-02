# Cadence — AI Content Studio

![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2-1C3C3C?logo=langchain&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)
![uv](https://img.shields.io/badge/uv-managed-DE5FE9?logo=uv&logoColor=white)
![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?logo=ruff&logoColor=black)
![Status](https://img.shields.io/badge/status-milestone%201%20of%208-orange)

**Cadence** is a multi-agent system built with **LangGraph** that turns real AI-engineering experience into Instagram content (carousels, captions and Reel scripts) in **Spanish and English**.

It is a portfolio project for production-grade agent engineering: typed graph state, cycles, conditional routing, human-in-the-loop, persistence, RAG, evaluation and observability. It is also a tool I use every week for my content brand, [@carinaconia](https://instagram.com/carinaconia).

> **Status:** the graph skeleton runs end to end with stub nodes. RAG, real LLM calls and human review come next. See the [roadmap](#roadmap).

---

## How it works

One run of the graph produces one piece of content. A writer and a critic loop until the draft passes a fixed rubric (or hits the revision limit), then a human has the final say.

```mermaid
flowchart TD
    START([START]) --> validate_input
    validate_input["🛡️ validate_input<br/><small>raw JSON → Pydantic</small>"] --> ideate
    ideate["💡 ideate<br/><small>3 ideas, pick 1</small>"] --> retrieve
    retrieve["📚 retrieve<br/><small>RAG over my notes</small>"] --> write
    write["✍️ write<br/><small>ES + EN draft, cited</small>"] --> critique
    critique{"⚖️ critique<br/><small>LLM-as-judge rubric</small>"}
    critique -- "fails · under 3 drafts" --> write
    critique -- "fails · 3 drafts" --> human_review
    critique -- "passes" --> human_review
    human_review{"🙋 human_review<br/><small>interrupt()</small>"}
    human_review -- "approved" --> publish
    human_review -- "edit + notes" --> write
    human_review -- "rejected" --> DONE([END])
    publish["📤 publish<br/><small>Instagram API · dry-run</small>"] --> DONE

    classDef llm fill:#EEF2FF,stroke:#6366F1,color:#1E1B4B
    classDef gate fill:#FEF3C7,stroke:#D97706,color:#451A03
    classDef io fill:#ECFDF5,stroke:#059669,color:#064E3B
    class ideate,write llm
    class critique,human_review gate
    class validate_input,retrieve,publish io
```

| Node | Job | Status |
|---|---|---|
| `validate_input` | Coerces raw input (API, Studio) into Pydantic models. Bad input fails here, before any LLM call. | ✅ real |
| `ideate` | Proposes 3 ideas for the requested pillar using trends and past post metrics. | 🧱 stub |
| `retrieve` | RAG over my knowledge base, returning chunks with sources. | 🧱 stub |
| `write` | Drafts slides, caption, hashtags and Reel script in ES and EN, citing chunks. | 🧱 stub |
| `critique` | Scores the draft on a 6-item rubric and suggests concrete fixes. | 🧱 stub |
| `human_review` | Pauses the graph so I can approve, edit or reject. | 🧱 stub |
| `publish` | Publishes through the Instagram Graph API. Idempotent, dry-run by default. | 🧱 stub |

### The critique rubric

Every item must score **4/5 or higher** to pass. One low score is enough to send the draft back, so a great voice can never hide an invented statistic.

| # | Item | What it checks |
|---|---|---|
| 1 | Pillar fit | Belongs to exactly one content pillar and speaks to its audience |
| 2 | Hook truthfulness | The hook is delivered by the content. No clickbait |
| 3 | Grounding | Every fact cites a retrieved chunk. No invented stats or quotes |
| 4 | Voice | Clear, warm, direct, practical. No corporate filler |
| 5 | Format | 7–10 slides, one idea per slide, CTA on the last one. Reel ≤ 45 s |
| 6 | Usefulness | Someone would save it to come back to it |

---

## Quickstart

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/ecarinagr5/cadence.git
cd cadence
uv sync
```

**Run the graph once from the terminal.** It prints each node's update as it runs:

```bash
uv run python -m cadence
uv run python -m cadence --audience non_technical --pillar ai_at_work --format reel
```

```text
── validate_input   request: {...}
── ideate           ideas: [...]  chosen_idea: {...}
── retrieve         context: [...]
── write            draft: {...}  revisions: 1
── critique         critique: {pillar_fit: 5, ...}
── human_review     human_decision: approved
── publish          publish_result: {dry_run: True}
```

**Open it in LangGraph Studio** to see the graph, launch runs and inspect state per node:

```bash
uv run langgraph dev
```

Then pick the `cadence` graph and submit:

```json
{"request": {"audience": "devs", "pillar": "build_in_public", "format": "carousel"}}
```

**Run the tests and the linter:**

```bash
uv run pytest -v
uv run ruff check .
```

---

## Design decisions

Each choice has a cost. These are the trade-offs I made on purpose.

| Decision | Why | Trade-off |
|---|---|---|
| `TypedDict` graph state holding **Pydantic models** | LLM output is validated at the node boundary, before it reaches the state. `TypedDict` keeps the state light. | A node writing the wrong type is not caught at runtime; tests cover it. |
| Explicit **`validate_input`** node | The API sends plain JSON and a `TypedDict` does not coerce it. LangGraph's `input_schema` documents input but does not validate it. | One extra node, but a single, visible trust boundary. |
| Content rules scored by **critique**, not enforced by models | A 6-slide carousel should be revised, not crash the run. Models only reject what can never be valid (wrong pillar for an audience, an edit without notes). | A "bad" draft can live in the state. That is what a draft is. |
| **All rubric items ≥ 4** instead of an average | A high score in one item must not hide a failure in grounding. | Stricter, so more loops and more LLM cost. |
| **Loop guard**: max 3 drafts, then a human | Bounded cost and latency. An LLM judge that never says yes cannot burn money. | Some drafts reach a human that one more loop might have fixed. |
| **Checkpointer type allowlist** | The checkpointer rebuilds classes named in saved state. Without an allowlist, a tampered database could run code. | Every new state model must be registered (a test fails if one is missing). |
| `create_graph()` / `build_graph()` split | Studio compiles the graph and brings its own persistence; our code brings ours. | Two entry points sharing one wiring function. |
| Node **overrides** for tests | Swap any node for a fake to test the loop guard or a rejection without an LLM. | Node names are strings. |

---

## Brand context

The graph serves a real content plan. Every post belongs to exactly one pillar; an idea that fits none is dropped.

```mermaid
flowchart LR
    subgraph Devs["👩‍💻 Devs · 60%"]
        P1["dev_to_ai_engineer<br/><small>RAG, agents, evals, interviews</small>"]
        P2["build_in_public<br/><small>Stride and Cadence progress</small>"]
    end
    subgraph Both["🤝 Both"]
        P4["ai_without_hype<br/><small>myths, news, opinion</small>"]
    end
    subgraph NonTech["💼 Non-technical · 40%"]
        P3["ai_at_work<br/><small>prompts, no-code workflows</small>"]
    end
```

| Day | Format | Goal |
|---|---|---|
| Tuesday | Carousel, 7–10 slides | Saves |
| Thursday | Reel script, 30–45 s | Reach |
| Saturday | Carousel or text post | Trust, comments |

Success is measured in **saves, shares, 3-second Reel retention and new subscribers**, never in likes alone.

---

## Project structure

```text
cadence/
├── src/cadence/
│   ├── __main__.py          # `python -m cadence`: run once, stream node updates
│   └── graph/
│       ├── state.py         # ContentState + Pydantic models
│       ├── routing.py       # conditional edges (pure functions)
│       ├── build.py         # create_graph() / build_graph() + checkpointer
│       ├── studio.py        # entry point for LangGraph Studio
│       └── nodes/           # one file per node
├── tests/                   # models, routing and full graph runs
├── langgraph.json           # LangGraph Studio / API config
├── pyproject.toml
└── CLAUDE.md                # full spec: brand plan, rules, milestones
```

---

## Roadmap

- [x] **1. Skeleton**: state, graph with stub nodes, in-memory checkpointer, tests, Studio
- [ ] **2. RAG**: ingest notes, chunk with metadata (language, audience, pillar, source), retrieve with sources
- [ ] **3. Write + critique loop** with Claude, structured outputs and the revision guard
- [ ] **4. Human-in-the-loop**: `interrupt()` + `Command(resume=...)`
- [ ] **5. FastAPI layer**: start a run, stream progress over SSE, resume after review
- [ ] **6. Evals**: rubric + golden set, scores per run
- [ ] **7. Instagram publishing** (dry-run first) and the metrics feedback loop
- [ ] **8. Portfolio polish**: demo GIF, deployment

---

## Tech stack

**LangGraph** (orchestration) · **Pydantic v2** (structured outputs) · **Claude** via `langchain-anthropic` (coming in milestone 3) · **pgvector** (vector store) · **Postgres checkpointer** (persistence) · **FastAPI + SSE** (API) · **LangSmith** (tracing) · **uv**, **ruff**, **pytest**

---

Built by **Carina González Ruiz**, Lead AI Engineer and Google Developer Expert.
