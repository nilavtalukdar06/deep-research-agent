from typing import Optional
from typing_extensions import NotRequired, TypedDict
from utils.objects import Analyst

class GenerateAnalystsState(TypedDict):
    topic: str
    max_analysts: int
    human_analyst_feedback: NotRequired[Optional[str]]
    analysts: NotRequired[list[Analyst]]
