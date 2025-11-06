from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(model="groq/compound")

class ChatbotState(TypedDict):
    messages: Annotated[list, add_messages]
    
def chat(state: ChatbotState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

def construct_chatbot_graph():
    graph_builder = StateGraph(ChatbotState)
    graph_builder.add_node("chatbot", chat)
    graph_builder.add_edge(START, "chatbot")
    graph_builder.add_edge("chatbot", END)
    return graph_builder

def display_graph(graph):
    print(graph.get_graph().draw_ascii())

def run_chatbot():
    graph = construct_chatbot_graph().compile()
    display_graph(graph)
    
    def stream_chatbot(input: str):
        response = graph.stream({"messages": [input]})
        for event in response:
            for value in event.values():
                print("Assistant:", value["messages"][-1].content)

    while True:
        try:
            user_input = input("User: ")
            if user_input.lower() in ["quit", "exit", "q"]:
                print("Goodbye!")
                break
            stream_chatbot(user_input)
        except Exception as e:
            print('ERROR', e)
            break

if __name__ == "__main__":
    run_chatbot()