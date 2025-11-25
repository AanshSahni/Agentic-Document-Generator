from typing import List, Optional, Literal
from pydantic import BaseModel, Field


SlideLayoutType = Literal["TITLE", "TITLE_AND_CONTENT", "SECTION_HEADER"]

class Slide(BaseModel):
    layout: SlideLayoutType = Field(description="The layout template to use.")
    
    title: str = Field(description="The main title text for the slide.")
    
    subtitle: Optional[str] = Field(None, description="Subtitle text. ONLY used if layout is 'TITLE'.")
    
    bullets: List[str] = Field(
        default_factory=list, 
        description="List of bullet points. ONLY used if layout is 'TITLE_AND_CONTENT'."
    )

class PresentationPlan(BaseModel):
    slides: List[Slide] = Field(description="The collection of slides.")


DocElementType = Literal["TITLE", "HEADING_1", "HEADING_2", "PARAGRAPH", "BULLET_POINT"]

class DocElement(BaseModel):
    type: DocElementType = Field(description="The type of content (Header, Paragraph, etc.).")
    content: str = Field(description="The actual text content.")

class DocumentPlan(BaseModel):
    topic: str = Field(description="The main topic of the document.")
    elements: List[DocElement] = Field(description="Ordered list of content blocks.")