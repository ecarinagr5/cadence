"""Wire the nodes into a StateGraph and compile it."""

from collections.abc import Callable

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.graph import END, START, StateGraph

from cadence.graph import nodes, state
from cadence.graph.routing import route_after_critique, route_after_human
from cadence.graph.state import ContentState

NodeFn = Callable[[ContentState], ContentState]

# Types the checkpointer may rebuild when it loads saved state. Without an
# allowlist, LangGraph deserializes any class named in the checkpoint, so a
# tampered database could run code. Add new state models here.
CHECKPOINT_TYPES = [
    state.Audience,
    state.Pillar,
    state.Language,
    state.ContentFormat,
    state.ContentRequest,
    state.Idea,
    state.RetrievedChunk,
    state.Slide,
    state.ContentVersion,
    state.Draft,
    state.RubricScore,
    state.Critique,
    state.HumanDecision,
    state.PublishResult,
]


def make_serializer() -> JsonPlusSerializer:
    return JsonPlusSerializer(allowed_msgpack_modules=CHECKPOINT_TYPES)


DEFAULT_NODES: dict[str, NodeFn] = {
    "validate_input": nodes.validate_input,
    "ideate": nodes.ideate,
    "retrieve": nodes.retrieve,
    "write": nodes.write,
    "critique": nodes.critique,
    "human_review": nodes.human_review,
    "publish": nodes.publish,
}


def create_graph(overrides: dict[str, NodeFn] | None = None) -> StateGraph:
    """Wire nodes and edges, without compiling.

    `overrides` replaces nodes by name (tests use it to inject fakes).
    Kept separate from compiling so LangGraph Studio can attach its own persistence.
    """
    node_fns = {**DEFAULT_NODES, **(overrides or {})}

    graph = StateGraph(ContentState)
    for name, fn in node_fns.items():
        graph.add_node(name, fn)

    graph.add_edge(START, "validate_input")
    graph.add_edge("validate_input", "ideate")
    graph.add_edge("ideate", "retrieve")
    graph.add_edge("retrieve", "write")
    graph.add_edge("write", "critique")
    graph.add_conditional_edges("critique", route_after_critique, ["write", "human_review"])
    graph.add_conditional_edges(
        "human_review",
        route_after_human,
        {"publish": "publish", "write": "write", "end": END},
    )
    graph.add_edge("publish", END)
    return graph


def build_graph(
    overrides: dict[str, NodeFn] | None = None,
    checkpointer: BaseCheckpointSaver | None = None,
):
    """Build and compile the graph for our own code (CLI, tests, later the API).

    `checkpointer` defaults to in-memory; production will pass a Postgres one.
    """
    graph = create_graph(overrides)
    return graph.compile(checkpointer=checkpointer or InMemorySaver(serde=make_serializer()))
