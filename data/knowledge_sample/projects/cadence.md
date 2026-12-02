---
language: en
audience: devs
pillar: build_in_public
---

# Cadence

Sample note. Cadence is a LangGraph system that turns my notes into Instagram content.

## Why a graph and not a single prompt

A single prompt cannot loop. The writer and the critic need a cycle with a
limit, and a human needs to be able to stop the run and resume it later.
A graph with a checkpointer gives both.

## Validating input at the boundary

The LangGraph API sends plain JSON. A TypedDict state does not convert it into
Pydantic models, so the first node validates the request once. Every later
node can trust the state.
