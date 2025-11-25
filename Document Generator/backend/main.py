from langchain_core.messages import HumanMessage
from graph import ppt_graph, word_graph
import uuid

def display_ppt_plan(event_data):
    if 'content_creator' not in event_data: return
    slides = event_data['content_creator'].get('slides', [])
    
    print(f"\nPPT Plan ({len(slides)} Slides)")
    print("="*40)
    for i, s in enumerate(slides):
        print(f"Slide {i+1} [{s.layout}]")
        print(f"Title: {s.title}")
        if s.subtitle: print(f"Subtitle: {s.subtitle}")
        if s.bullets:
            print("Bullets:")
            for b in s.bullets: print(f" - {b}")
        print("-" * 20)

def display_doc_plan(event_data):
    if 'word_content_creator' not in event_data: return
    elements = event_data['word_content_creator'].get('document_plan', [])
    
    print(f"\nDOCUMENT PLAN ({len(elements)} Blocks)")
    print("="*40)
    for i, el in enumerate(elements):
        if el.type == "TITLE":
            print(f"\n# {el.content.upper()}")
        elif el.type == "HEADING_1":
            print(f"\n## {el.content}")
        elif el.type == "HEADING_2":
            print(f"\n### {el.content}")
        elif el.type == "BULLET_POINT":
            print(f"  • {el.content}")
        else:
            print(f"{el.content}")
            
    print("="*40 + "\n")

def main():
    print("What would you like to generate?\n\n1. PowerPoint Presentation\n2. Word Document")
    choice = input("Enter 1 or 2:  ")
    if choice == "1":
        run_ppt_generation()
    elif choice == "2":
        run_word_generation()
    else:
        print("Invalid choice. Please enter 1 or 2.")

def run_ppt_generation():
    print("\nSpecify the topic for the powerpoint presentation.")
    topic = input("Topic: ")
    max_slides = input("Maximum number of slides (default 10): ")
    max_slides = int(max_slides) if max_slides.isdigit() else 10
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    for event in ppt_graph.stream({"messages": [HumanMessage(content=topic)], "max_slides": max_slides}, config=config):
        display_ppt_plan(event)
    snapshot = ppt_graph.get_state(config)
    final_schema_objects = snapshot.values["slides"]

    user_input = input("Enter your feedback(OK to generate ppt): ")
    while user_input.lower() != "ok":
        for event in ppt_graph.stream({"messages": [HumanMessage(content=user_input)], "max_slides": 7}, config=config):
            display_ppt_plan(event)
        snapshot = ppt_graph.get_state(config)
        final_schema_objects = snapshot.values["slides"]
        user_input = input("Enter your feedback(OK to generate ppt): ")

    for event in ppt_graph.stream(None, config=config):
        pass
    print("\nPresentation generation completed!\nHere is the final ppt schema:\n")
    print(final_schema_objects)

def run_word_generation():
    print("\nSpecify the topic for the Word document.")
    topic = input("Topic: ")
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    for event in word_graph.stream({"messages": [HumanMessage(content=topic)]}, config=config):
        display_doc_plan(event)

    snapshot = word_graph.get_state(config)
    final_schema_objects = snapshot.values["document_plan"]

    user_input = input("Enter your feedback(OK to generate document): ")
    while user_input.lower() != "ok":
        for event in word_graph.stream({"messages": [HumanMessage(content=user_input)]}, config=config):
            display_doc_plan(event)
        snapshot = word_graph.get_state(config)
        final_schema_objects = snapshot.values["document_plan"]
        user_input = input("Enter your feedback(OK to generate document): ")

    for event in word_graph.stream(None, config=config):
        pass

    print("\nDocument generation completed!\nHere is the final document schema:\n")
    print(final_schema_objects)
main()