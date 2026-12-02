"""Entry point for LangGraph Studio (`langgraph dev`).

Studio's server compiles the graph and provides its own persistence, so we
export the uncompiled StateGraph. Our own code uses `build_graph()` instead.
"""

from cadence.graph.build import create_graph

graph = create_graph()
