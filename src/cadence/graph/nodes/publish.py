"""publish: schedule or publish through the Instagram Graph API.

STUB (milestone 1): always dry-run. Real version arrives in milestone 7.
"""

from cadence.graph.state import ContentState, PublishResult


def publish(state: ContentState) -> ContentState:
    return {"publish_result": PublishResult(draft_id=state["draft"].draft_id, dry_run=True)}
