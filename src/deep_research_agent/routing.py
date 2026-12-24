from langchain_core.messages import AIMessage, HumanMessage
from langgraph.types import Send
from deep_research_agent.state import GenerateAnalystsState, InterviewState, ResearchGraphState

def should_continue(state: GenerateAnalystsState):
    human_feedback = state.get("human_analyst_feedback", None)
    if human_feedback:
        return "create_analysts"
    return "END"
def route_messages(state: InterviewState, name: str = "expert"):
    messages = state.get("messages")
    max_turns = state.get("max_turns", 2)
    num_of_responses = len([m for m in messages if isinstance(m, AIMessage) and m.name == name])
    if num_of_responses >= max_turns:
        return "save_interview"
    return "generate_question"
def initiate_all_interviews(state: ResearchGraphState):
    human_analyst_feedback = state.get("human_analyst_feedback", None)
    if human_analyst_feedback:
        return "create_analysts"
    else:
        topic = state["topic"]
        return [
            Send("conduct_interview", {
                "analyst": analyst,
                "messages": [HumanMessage(content=f"so you said you were writing an article on {topic}")]
            }) for analyst in state.get("analysts")
        ]
        