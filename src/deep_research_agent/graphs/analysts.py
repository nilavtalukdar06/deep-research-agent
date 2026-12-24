from langgraph.graph import END, START, StateGraph

from deep_research_agent.nodes.analysts import create_analysts, human_feedback
from deep_research_agent.routing import should_continue
from deep_research_agent.state import GenerateAnalystsState

builder = StateGraph(GenerateAnalystsState)

builder.add_node("create_analysts", create_analysts)
builder.add_node("human_feedback", human_feedback)

builder.add_edge(START, "create_analysts")
builder.add_edge("create_analysts", "human_feedback")
builder.add_conditional_edges(
    "human_feedback",
    should_continue,
    {"create_analysts": "create_analysts", "END": END}
)

graph = builder.compile()
