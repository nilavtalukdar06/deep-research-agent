from langchain_core.messages import AIMessage
from utils.states import GenerateAnalystsState, InterviewState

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
