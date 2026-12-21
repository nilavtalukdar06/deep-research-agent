from typing import TypedDict
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from utils.objects import Perspectives
from utils.states import GenerateAnalystsState
from utils.models import model
from utils.prompts import get_create_analysts_prompt

load_dotenv()

def create_analysts(state: GenerateAnalystsState) -> TypedDict:
    topic = state["topic"]
    max_analysts = state["max_analysts"]
    human_analyst_feedback = state.get("human_analyst_feedback")
    prompt = get_create_analysts_prompt(topic, human_analyst_feedback, max_analysts)
    structured_model = model.with_structured_output(Perspectives)
    structured_outputs = structured_model.invoke([SystemMessage(content=prompt)] + [HumanMessage(content="please generate these set of analysts")])
    return {"analysts": structured_outputs.analysts}
