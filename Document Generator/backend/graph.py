from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from Agents import PPTAgentState as AgentState, WordAgentState
from nodes import create_ppt, make_ppt_content, ppt_human_review_node, ppt_router, make_word_content, word_human_review_node, create_word, word_router

SlideLayoutType = Literal["TITLE", "TITLE_AND_CONTENT", "SECTION_HEADER"]

ppt_builder = StateGraph(AgentState)

ppt_builder.add_node("content_creator", make_ppt_content)
ppt_builder.add_node("ppt_human_review", ppt_human_review_node)
ppt_builder.add_node("ppt_generator", create_ppt)

ppt_builder.add_edge(START, "content_creator")
ppt_builder.add_edge("content_creator", "ppt_human_review")
ppt_builder.add_conditional_edges(
    "ppt_human_review", 
    ppt_router, 
    ["content_creator", "ppt_generator"]
)

ppt_builder.add_edge("ppt_generator", END)

checkpointer = MemorySaver()
ppt_graph = ppt_builder.compile(
    interrupt_before=['ppt_human_review'],
    checkpointer=checkpointer
)

docs_builder = StateGraph(WordAgentState)

docs_builder.add_node("word_content_creator", make_word_content)
docs_builder.add_node("word_human_review", word_human_review_node)
docs_builder.add_node("word_generator", create_word)

docs_builder.add_edge(START, "word_content_creator")
docs_builder.add_edge("word_content_creator", "word_human_review")
docs_builder.add_conditional_edges("word_human_review", word_router, ["word_content_creator", "word_generator"])
docs_builder.add_edge("word_generator", END)

checkpointer = MemorySaver()
word_graph = docs_builder.compile(interrupt_before=["word_human_review"], checkpointer=checkpointer)