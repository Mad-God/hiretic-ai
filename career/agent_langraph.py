from dotenv import load_dotenv
from typing import Annotated, Literal
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field
from typing_extensions import TypedDict
import os
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

llm = ChatGoogleGenerativeAI(
    model= "gemini-2.0-flash",
    temperature=1.0,
    max_retries=2,
    google_api_key=api_key,
)

llm.invoke



class ResumeJson(BaseModel):
    message: str = Field(
        ...,
        description="JSON String for the parsed resume data."
    )


class State(TypedDict):
    messages: Annotated[list, add_messages]
    message_type: str or None


def classify_message(state: State):
    classifier_llm = llm.with_structured_output(ResumeJson)
    with open("career/resume_parsing_prompt.txt", "r", encoding="utf-8") as file:
        print("reading prompt file.")
        resume_parsing_prompt = file.read()
    with open("dummy_resume_pdf_extracted_text.txt", "r", encoding='utf-8') as file:
        resume_data = file.read()
    
    resume_parsing_prompt_with_resume_data = resume_parsing_prompt + resume_data

    result = classifier_llm.invoke([
        {
            "role": "system",
            "content": "Return a JSON string data. No extra characters apart from the output JSON string.",
        },
        {"role": "user", "content": resume_parsing_prompt_with_resume_data}
    ])
    return {"message_type": result.message}


graph_builder = StateGraph(State)

graph_builder.add_node("resume_parser", classify_message)

graph_builder.add_edge(START, "resume_parser")
graph_builder.add_edge("resume_parser", END)

graph = graph_builder.compile()


def run_chatbot():
    state = {"messages": [], "message_type": None}

    while True:
        user_input = input("Message: ")
        if user_input == "exit":
            print("Bye")
            break
        with open("career/resume_parsing_prompt.txt", "r", encoding='utf-8') as file:
            
            user_input = file.read()

        state["messages"] = state.get("messages", []) + [
            {"role": "user", "content": user_input}
        ]

        state = graph.invoke(state)

        if state.get("messages") and len(state["messages"]) > 0:
            last_message = state["messages"][-1]
            print(f"Assistant: {last_message.content}")


if __name__ == "__main__":
    run_chatbot()
