from langgraph.graph import END, START, StateGraph

from deep_research_agent.graphs.interview import interview_builder
from deep_research_agent.nodes.analysts import create_analysts, human_feedback
from deep_research_agent.nodes.report import finalize_report, write_conclusion, write_introduction, write_report
from deep_research_agent.routing import initiate_all_interviews
from deep_research_agent.state import ResearchGraphState

builder = StateGraph(ResearchGraphState)

builder.add_node("create_analysts", create_analysts)
builder.add_node("human_feedback", human_feedback)
builder.add_node("conduct_interview", interview_builder.compile())
builder.add_node("write_report", write_report)
builder.add_node("write_introduction", write_introduction)
builder.add_node("write_conclustion", write_conclusion)
builder.add_node("finalize_report", finalize_report)

builder.add_edge(START, "create_analysts")
builder.add_edge("create_analysts", "human_feedback")
builder.add_conditional_edges("human_feedback", initiate_all_interviews, ["create_analysts", "conduct_interview"])
builder.add_edge("conduct_interview", "write_report")
builder.add_edge("conduct_interview", "write_introduction")
builder.add_edge("conduct_interview", "write_conclustion")
builder.add_edge(["write_report", "write_introduction", "write_conclustion"], "finalize_report")
builder.add_edge("finalize_report", END)

graph = builder.compile()
