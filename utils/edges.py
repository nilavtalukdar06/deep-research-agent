from utils.states import GenerateAnalystsState

def should_continue(state: GenerateAnalystsState):
    human_feedback = state.get("human_analyst_feedback", None)
    if human_feedback:
        return "create_analysts"
    return "END"
