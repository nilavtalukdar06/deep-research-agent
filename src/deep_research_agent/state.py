from operator import add
from typing import Annotated, Optional
from typing_extensions import NotRequired, TypedDict
from deep_research_agent.schemas import Analyst
from langchain_core.messages import AnyMessage
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages

class GenerateAnalystsState(TypedDict):
    topic: str
    max_analysts: int
    messages: Annotated[list[AnyMessage], add_messages]
    human_analyst_feedback: NotRequired[Optional[str]]
    analysts: NotRequired[list[Analyst]]
class InterviewState(MessagesState):
    max_turns: int
    context: Annotated[list, add]
    analyst: Analyst
    interview: str
    sections: list
class ResearchGraphState(TypedDict):
    topic: str
    max_analysts: int
    messages: Annotated[list[AnyMessage], add_messages]
    human_analyst_feedback: NotRequired[Optional[str]]
    analysts: NotRequired[list[Analyst]]
    sections: Annotated[list, add]
    introduction: str
    content: str
    conclusion: str
    final_report: str
