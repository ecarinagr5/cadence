"""Routing functions for conditional edges.

They only read the state and return the name of the next step. No side effects,
so they are trivial to unit test.
"""

from typing import Literal

from cadence.graph.state import MAX_REVISIONS, ContentState, Critique

PASS_SCORE = 4  # every rubric item must reach this score


def critique_passes(critique: Critique) -> bool:
    scores = [
        critique.pillar_fit,
        critique.hook_truthfulness,
        critique.grounding,
        critique.voice,
        critique.format,
        critique.usefulness,
    ]
    return all(item.score >= PASS_SCORE for item in scores)


def route_after_critique(state: ContentState) -> Literal["write", "human_review"]:
    if critique_passes(state["critique"]):
        return "human_review"
    if state["revisions"] >= MAX_REVISIONS:
        return "human_review"  # loop guard: a human decides
    return "write"


def route_after_human(state: ContentState) -> Literal["publish", "write", "end"]:
    action = state["human_decision"].action
    if action == "approved":
        return "publish"
    if action == "edit":
        return "write"
    return "end"
