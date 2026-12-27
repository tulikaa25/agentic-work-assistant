import os

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, MessagesState, StateGraph

# main.py: client = genai.Client()
llm = ChatGoogleGenerativeAI(model=os.environ["GEMINI_MODEL"])


def call_model(state: MessagesState):  # state["messages"] is main.py's history
    reply = llm.invoke(state["messages"])
    return {"messages": [reply]}  # main.py: history.append(...)



builder = StateGraph(MessagesState)
builder.add_node("model", call_model)
builder.add_edge(START, "model")
builder.add_edge("model", END)
graph = builder.compile()

messages = []  #the conversation history
while True:
    text = input("You: ")
    if text == "quit":
        break
    #represents 1 turn
    result = graph.invoke({"messages": messages + [("user", text)]})
    messages = result["messages"]
    print("Assistant:", messages[-1].text)
