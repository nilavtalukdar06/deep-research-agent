from typing import TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.types import interrupt

from deep_research_agent.llm import model
from deep_research_agent.prompts.analysts import get_create_analysts_prompt, get_feedback_response_prompt
from deep_research_agent.schemas import FeedbackResponse, Perspectives
from deep_research_agent.state import GenerateAnalystsState


def create_analysts(state: GenerateAnalystsState) -> TypedDict:
    topic = state["topic"]
    max_analysts = state["max_analysts"]
    human_analyst_feedback = state.get("human_analyst_feedback")
    prompt = get_create_analysts_prompt(topic, human_analyst_feedback, max_analysts)
    structured_model = model.with_structured_output(Perspectives)
    structured_outputs = structured_model.invoke([SystemMessage(content=prompt)] + [HumanMessage(content="please generate these set of analysts")])
    summary = "\n\n".join(analyst.persona for analyst in structured_outputs.analysts)
    return {
        "analysts": structured_outputs.analysts,
        "messages": [AIMessage(content=f"Generated analysts:\n\n{summary}")],
    }


def human_feedback(state: GenerateAnalystsState) -> TypedDict:
    analysts = []
    for analyst in state.get("analysts", []):
        if hasattr(analyst, "model_dump"):
            analysts.append(analyst.model_dump())
        else:
            analysts.append(analyst)
    feedback = interrupt({
        "question": "Are these analysts ok for you?",
        "analysts": analysts,
        "instructions": "Return feedback to regenerate analysts or return continue/okay to approve and continue"
    })
    if feedback is None:
        return {"human_analyst_feedback": None}
    if isinstance(feedback, str):
        feedback = feedback.strip()
        if feedback == "":
            return {"human_analyst_feedback": None}
        prompt = get_feedback_response_prompt(feedback)
        strcutured_output = model.with_structured_output(FeedbackResponse).invoke([SystemMessage(content=prompt)] + [HumanMessage(content="please generate the feedback response according to the given feedback")])
        if strcutured_output.decision == "revise":
            return {"human_analyst_feedback": feedback, "messages": [HumanMessage(content=feedback)]}
        return {"human_analyst_feedback": None, "messages": [HumanMessage(content=feedback)]}
    return {"human_analyst_feedback": None}
