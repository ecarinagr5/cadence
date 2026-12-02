"""human_review: pause so I can approve, edit or reject.

STUB (milestone 1): auto-approves. Milestone 4 replaces this with `interrupt()`.
"""

from cadence.graph.state import ContentState, HumanDecision


def human_review(state: ContentState) -> ContentState:
    return {"human_decision": HumanDecision(action="approved")}
