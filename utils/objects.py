from pydantic import BaseModel, Field
from typing import List, Literal

class Analyst(BaseModel):
    name: str = Field(description="name of the research analyst")
    affiliation: str = Field(description="primary affiliation of the research analyst")
    role: str = Field(description="role of the analyst in the context of the topic")
    description: str = Field(description="description of the analyst about it's focus, concern and motive about the topic")
    @property
    def persona(self):
        return f"Name: {self.name}\nRole: {self.role}\nAffiliation: {self.affiliation}\nDescription: {self.description}"
class Perspectives(BaseModel):
    analysts: List[Analyst] = Field(description="comprehensive list of analysts with their roles and affiliations")
class FeedbackResponse(BaseModel):
    decision: Literal["approve", "revise"] = Field(description="approve to keep the current analysts and continue, revise to regenerate them")
class SearchQuery(BaseModel):
    search_query: str = Field(description="create a search query for the web search for the given question and the existing context")
