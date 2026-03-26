from langgraph.graph import StateGraph, END
from state import AgentState

from nodes.ingest import run as ingest
from nodes.retrieve import run as retrieve
from nodes.respond import run as respond

def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("ingest", ingest)
    graph.add_node("retrieve", retrieve)
    graph.add_node("respond", respond)

    graph.set_entry_point("ingest")

    graph.add_edge("ingest", "retrieve")
    graph.add_edge("retrieve", "respond")
    graph.add_edge("respond", END)

    return graph.compile()