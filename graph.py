from langgraph.graph import StateGraph, START, END
from state import ResearchState
from agents.planner import planner_agent
from agents.researcher import researcher_agent
from agents.writer import writer_agent
from agents.critic import critic_agent
from agents.publisher import publisher_agent
import settings
<<<<<<< HEAD

=======
from agents.guard import guard_agent
>>>>>>> 4b00f85 (Second Commit)

def route_after_critic(state: dict) -> str:
    if state.get("approved") or state.get("revision_count", 0) >= settings.MAX_REVISIONS:
        return "publisher"
    return "writer"


def build_graph():
    g = StateGraph(ResearchState)
    g.add_node("planner", planner_agent)
    g.add_node("researcher", researcher_agent)
    g.add_node("writer", writer_agent)
    g.add_node("critic", critic_agent)
    g.add_node("publisher", publisher_agent)
<<<<<<< HEAD

    g.add_edge(START, "planner")
=======
    g.add_node("guard", guard_agent)

    
    g.add_edge(START, "guard")        # replaces: g.add_edge(START, "planner")
    g.add_edge("guard", "planner")
>>>>>>> 4b00f85 (Second Commit)
    g.add_edge("planner", "researcher")
    g.add_edge("researcher", "writer")
    g.add_edge("writer", "critic")
    g.add_conditional_edges(
        "critic", route_after_critic, {"writer": "writer", "publisher": "publisher"}
    )
    g.add_edge("publisher", END)
    return g.compile()