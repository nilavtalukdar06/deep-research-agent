from typing import TypedDict
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import interrupt
from utils.objects import FeedbackResponse, Perspectives
from utils.states import GenerateAnalystsState
from utils.models import model
from utils.prompts import get_create_analysts_prompt, get_feedback_response_prompt

load_dotenv()

def create_analysts(state: GenerateAnalystsState) -> TypedDict:
    topic = state["topic"]
    max_analysts = state["max_analysts"]
    human_analyst_feedback = state.get("human_analyst_feedback")
    prompt = get_create_analysts_prompt(topic, human_analyst_feedback, max_analysts)
    structured_model = model.with_structured_output(Perspectives)
    structured_outputs = structured_model.invoke([SystemMessage(content=prompt)] + [HumanMessage(content="please generate these set of analysts")])
    return {"analysts": structured_outputs.analysts}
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
            return {"human_analyst_feedback": feedback}
    return {"human_analyst_feedback": None}
