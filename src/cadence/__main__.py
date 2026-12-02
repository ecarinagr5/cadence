"""Run the graph once from the terminal and print what each node returns.

Usage:
    uv run python -m cadence
    uv run python -m cadence --audience non_technical --pillar ai_at_work --format carousel
"""

import argparse
from uuid import uuid4

from cadence.graph.build import build_graph
from cadence.graph.state import Audience, ContentFormat, ContentRequest, Pillar


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one Cadence content graph.")
    parser.add_argument("--audience", choices=[a.value for a in Audience], default="devs")
    parser.add_argument("--pillar", choices=[p.value for p in Pillar], default="build_in_public")
    parser.add_argument("--format", choices=[f.value for f in ContentFormat], default="carousel")
    args = parser.parse_args()

    request = ContentRequest(audience=args.audience, pillar=args.pillar, format=args.format)
    run_id = uuid4().hex[:8]
    config = {"configurable": {"thread_id": run_id}}
    print(f"run_id={run_id}  request={request.model_dump(mode='json')}\n")

    graph = build_graph()
    # stream_mode="updates" yields {node_name: partial_state_update} after each node.
    for step in graph.stream({"request": request}, config, stream_mode="updates"):
        for node, update in step.items():
            print(f"── {node}")
            for key, value in update.items():
                shown = value.model_dump(mode="json") if hasattr(value, "model_dump") else value
                print(f"   {key}: {str(shown)[:110]}")

    final = graph.get_state(config).values
    print(f"\nDone. revisions={final['revisions']}  publish={final.get('publish_result')}")


if __name__ == "__main__":
    main()
