from langgraph.graph.message import MessagesState
from typing import List, Optional
from pydantic import Field
from Models import Slide, DocElement

class PPTAgentState(MessagesState):
    slides: List[Slide] = Field(default_factory=list)
    max_slides: int = Field(10, description="Maximum number of slides as specifed by the user.")
    human_feedback: Optional[str] = Field(None)

class WordAgentState(MessagesState):
    document_plan: List[DocElement] = Field(default_factory=list)
    human_feedback: Optional[str] = Field(None)