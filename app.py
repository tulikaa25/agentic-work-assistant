"""Web chat page for the LangGraph assistant.
"""

import os
import uuid

import streamlit as st
from langgraph.types import Command

st.set_page_config(page_title="Work Assistant")


try:
    for name in ("GEMINI_API_KEY", "GEMINI_MODEL", "DATABASE_URL"):
        if name in st.secrets:
            os.environ[name] = st.secrets[name]
except FileNotFoundError:
    pass 


@st.cache_resource  # build once, not on every click
def load_graph():
    from graph_app import graph  # imported here, after the settings above

    return graph  # it already saves its state in assistant.db


graph = load_graph()
from chats import get_messages, list_conversations, save_message

# Streamlit reruns this file on every action, so keep the open chat in session_state
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())  # every new chat gets its own id

thread_id = st.session_state.thread_id
config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 11}


def open_chat(chosen_id):
    st.session_state.thread_id = chosen_id


def run_graph(graph_input):
    try:
        with st.spinner("Thinking..."):
            result = graph.invoke(graph_input, config)
    except Exception as error:
        print("graph failed:", error)
        save_message(thread_id, "assistant", "Sorry, something went wrong. Please try again.")
        return
    if "__interrupt__" in result:
        reply = result["__interrupt__"][0].value.replace(" (yes/no)", "")
    else:
        reply = result["messages"][-1].text
    save_message(thread_id, "assistant", reply)


# A run that was cut off (crash or restart) is finished once, when its chat is opened
snapshot = graph.get_state(config)
if snapshot.next and not snapshot.interrupts and st.session_state.get("checked") != thread_id:
    run_graph(None)  # None means "carry on from the saved step"
st.session_state.checked = thread_id

st.title("Work Assistant")
st.sidebar.button("+ New chat", on_click=open_chat, args=(str(uuid.uuid4()),))
for chat in list_conversations():
    st.sidebar.button(chat["title"], key=chat["thread_id"], on_click=open_chat, args=(chat["thread_id"],))

for message in get_messages(thread_id):
    st.chat_message(message["role"]).markdown(message["text"])

# Read from the saved state, so a waiting question is still there after a refresh
waiting = bool(graph.get_state(config).interrupts)

if text := st.chat_input("Ask about your tasks or project", disabled=waiting):
    save_message(thread_id, "user", text)
    st.chat_message("user").markdown(text)
    run_graph({"messages": [("user", text)]})
    st.rerun()

if waiting:
    yes, no = st.columns(2)
    for column, label, answer in ((yes, "Yes", "yes"), (no, "No", "no")):
        if column.button(label, use_container_width=True):
            save_message(thread_id, "user", label)
            run_graph(Command(resume=answer))
            st.rerun()
