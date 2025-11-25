from langchain_core.messages import SystemMessage, HumanMessage
from pptx import Presentation
from docx import Document
from Agents import PPTAgentState, WordAgentState
from Models import PresentationPlan, DocumentPlan
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv
import os
from instructions import ppt_instructions, word_instructions

load_dotenv()

model = AzureChatOpenAI(
    api_key=os.getenv("API_KEY"),
    azure_deployment=os.getenv("MODEL_NAME"),
    azure_endpoint=os.getenv("AZURE_ENDPOINT"),
    api_version=os.getenv("API_VERSION"),
)

def make_ppt_content(state: PPTAgentState):
    planner_instructions = ppt_instructions

    messages = state.get('messages', [])
    user_request = messages[-1].content if messages else "Create a presentation"
    current_slides = state.get('slides', [])
    
    current_plan_str = str([s.model_dump() for s in current_slides]) if current_slides else "None"

    structured_llm = model.with_structured_output(PresentationPlan)

    system_message = planner_instructions.format(
        user_request=user_request,
        max_slides=state.get("max_slides", 10),
        current_plan=current_plan_str,
        human_feedback=state.get("human_feedback") or "None"
    )

    content = structured_llm.invoke([SystemMessage(content=system_message), HumanMessage(content="Generate the plan.")])
    
    return {"slides": content.slides, "human_feedback": None}

def ppt_human_review_node(state: PPTAgentState):
    """ No-op node for interrupt. """
    pass

def ppt_router(state: PPTAgentState):
    if state.get('human_feedback'):
        return "content_creator"
    return "ppt_generator"


def create_ppt(state: PPTAgentState):
    slides_plan = state["slides"]
    output_folder = "generated_ppts"
    output_filename = "generated_presentation.pptx"
    
    os.makedirs(output_folder, exist_ok=True)
    file_path = os.path.join(output_folder, output_filename)
    
    prs = Presentation()
    
    LAYOUT_MAP = {
        "TITLE": 0,
        "TITLE_AND_CONTENT": 1,
        "SECTION_HEADER": 2
    }

    for slide_data in slides_plan:
        layout_idx = LAYOUT_MAP.get(slide_data.layout, 1) 
        slide_layout = prs.slide_layouts[layout_idx]
        slide = prs.slides.add_slide(slide_layout)
        
        if slide.shapes.title:
            slide.shapes.title.text = slide_data.title
            
        if slide_data.layout == "TITLE":
            if slide_data.subtitle and len(slide.placeholders) > 1:
                slide.placeholders[1].text = slide_data.subtitle
                
        elif slide_data.layout == "TITLE_AND_CONTENT":
            if len(slide.placeholders) > 1:
                body_shape = slide.placeholders[1]
                tf = body_shape.text_frame
                
                tf.clear() 
                
                if slide_data.bullets:
                    tf.text = slide_data.bullets[0]
                    
                    for bullet_text in slide_data.bullets[1:]:
                        p = tf.add_paragraph()
                        p.text = bullet_text
                        p.level = 0
    prs.save(file_path)
    
    return {"messages": [SystemMessage(content=f"Presentation saved successfully as {output_filename}")]}




def make_word_content(state: WordAgentState):
    planner_instructions = word_instructions
    messages = state.get('messages', [])
    user_request = messages[-1].content if messages else "Create a document"
    current_docs = state.get('document_plan', []) # We use a different key in state
    
    current_plan_str = str([b.model_dump() for b in current_docs]) if current_docs else "None"
    
    structured_llm = model.with_structured_output(DocumentPlan)
    
    system_message = planner_instructions.format(
        user_request=user_request,
        current_plan=current_plan_str,
        human_feedback=state.get("human_feedback") or "None"
    )
    
    plan_result = structured_llm.invoke([
        SystemMessage(content=system_message),
        HumanMessage(content="Generate the document plan.")
    ])
    
    return {
        "document_plan": plan_result.elements,
        "human_feedback": None
    }

def create_word(state: WordAgentState):
    doc_plan = state["document_plan"]
    
    output_folder = "generated_docs"
    output_filename = "generated_report.docx"
    
    os.makedirs(output_folder, exist_ok=True)
    file_path = os.path.join(output_folder, output_filename)
    
    doc = Document()
    
    for element in doc_plan:
        if element.type == "TITLE":
            doc.add_heading(element.content, 0)
        elif element.type == "HEADING_1":
            doc.add_heading(element.content, 1)
        elif element.type == "HEADING_2":
            doc.add_heading(element.content, 2)
        elif element.type == "PARAGRAPH":
            doc.add_paragraph(element.content)
        elif element.type == "BULLET_POINT":
            doc.add_paragraph(element.content, style='List Bullet')
    doc.save(file_path)
    
    return {"messages": [SystemMessage(content=f"Document saved successfully at {file_path}")]}

def word_human_review_node(state: WordAgentState):
    """ No-op node for interrupt. """
    pass

def word_router(state: WordAgentState):
    if state.get('human_feedback'):
        return "word_content_creator"
    return "word_generator"