# import streamlit as st
# from basic_chatbot import workflow as chatbot,retrieve_thread
# from langchain_core.messages import HumanMessage


# def make_title(text: str, max_len: int = 30) -> str:
#     title = text.strip().split("\n")[0]
#     return title[:max_len] + ("…" if len(title) > max_len else "")

# def unique_title(title: str) -> str:
#     original = title
#     i = 1
#     while title in st.session_state["threads"]:
#         title = f"{original} ({i})"
#         i += 1
#     return title

# # def generate_title_with_llm(text: str) -> str:
# #     prompt = (
# #         "Generate a short, clear chat title (max 6 words) for the following message. "
# #         "Do not use quotes or punctuation.\n\n"
# #         f"Message: {text}"
# #     )

# #     try:
# #         response = chatbot.invoke(
# #             {"messages": [HumanMessage(content=prompt)]}
# #         )
# #         title = response["messages"][-1].content.strip()
# #         return title
# #     except Exception:
# #         return make_title(text)

# def generate_title_with_llm(text: str) -> str:
#     prompt = (
#         "Create a short chat title (3–4 words) summarizing the user message. "
#         "Use meaningful words, do not copy it verbatim.\n\n"
#         f"Message: {text}"
#     )

#     try:
#         response = chatbot.invoke(
#             {"messages": [HumanMessage(content=prompt)]},
#             config={"configurable": {"thread_id": "title-gen"}},  # optional stateless thread
#         )
#         title = response["messages"][-1].content.strip()
#         # fallback if it’s identical to input
#         if title.lower() == text.lower() or len(title.split()) < 2:
#             title = "New Conversation"
#         return title
#     except Exception:
#         return make_title(text)



# # -------------------------
# # INIT SESSION STATE (FIRST)
# # -------------------------
# if "threads" not in st.session_state:
#     st.session_state["threads"] = {}

# if "current_thread" not in st.session_state:
#     st.session_state["current_thread"] = None

# if not st.session_state["current_thread"]:
#     st.info("Start a new conversation by typing a message")

# # -------------------------
# # SIDEBAR
# # -------------------------
# st.sidebar.title("My Conversation")

# if st.sidebar.button("New Chat"):
#     # thread_id = f"thread-{len(st.session_state['threads']) + 1}"
#     # st.session_state["threads"][thread_id] = []
#     # st.session_state["current_thread"] = thread_id
#     st.session_state["current_thread"] = None

# st.sidebar.markdown("### Chats")

# for thread_id in st.session_state["threads"]:
#     if st.sidebar.button(thread_id, key=thread_id):
#         st.session_state["current_thread"] = thread_id

# # -------------------------
# # LOAD MESSAGES
# # -------------------------
# if st.session_state["current_thread"]:
#     message_history = st.session_state["threads"][st.session_state["current_thread"]]
# else:
#     message_history = []

# for message in message_history:
#     with st.chat_message(message["role"]):
#         st.text(message["content"])

# # -------------------------
# # HELPERS
# # -------------------------
# def is_goodbye(text: str) -> bool:
#     goodbye_words = ["bye", "goodbye", "exit", "quit", "see you"]
#     return any(word in text.lower() for word in goodbye_words)

# # -------------------------
# # CHAT INPUT
# # -------------------------
# user_input = st.chat_input("Type here")

# if user_input:

#     # Auto-create thread if none exists
#     if not st.session_state["current_thread"]:
#         # #thread_id = f"thread-{len(st.session_state['threads']) + 1}"
#         # st.session_state["threads"][thread_id] = []
#         # st.session_state["current_thread"] = thread_id
#         # title = unique_title(user_input)
#         raw_title = generate_title_with_llm(user_input)
#         title = unique_title(make_title(raw_title))

#         st.session_state["threads"][title] = []
#         st.session_state["current_thread"] = title


#     # Save user message
#     st.session_state["threads"][st.session_state["current_thread"]].append(
#         {"role": "user", "content": user_input}
#     )

#     with st.chat_message("user"):
#         st.text(user_input)

#     if is_goodbye(user_input):
#         with st.chat_message("assistant"):
#             st.text("Bye! Have a great day.")

#         st.session_state["threads"][st.session_state["current_thread"]].append(
#             {"role": "assistant", "content": "Bye! Have a great day."}
#         )
#         st.stop()
#     CONFIG = {
#     "configurable": {
#         "thread_id": st.session_state["current_thread"]
#     }
# }   
#     with st.chat_message("assistant"):
#         ai_message = st.write_stream(
#             chunk.content
#             for chunk, _ in chatbot.stream(
#                 {"messages": [HumanMessage(content=user_input)]},
#                 config=CONFIG,
#                 stream_mode="messages",
#             )
#         )

#     st.session_state["threads"][st.session_state["current_thread"]].append(
#         {"role": "assistant", "content": ai_message}
#     )

import streamlit as st
from chatbot.chatbot import workflow as chatbot, retrieve_thread
from langchain_core.messages import HumanMessage
from chatbot.chatbot import ChatState, BaseMessage
from typing import Annotated
from langgraph.graph.message import add_messages

# -------------------------
# Helper functions
# -------------------------

def make_title(text: str, max_len: int = 30) -> str:
    title = text.strip().split("\n")[0]
    return title[:max_len] + ("…" if len(title) > max_len else "")

def unique_title(title: str, existing_titles: list) -> str:
    original = title
    i = 1
    while title in existing_titles:
        title = f"{original} ({i})"
        i += 1
    return title

def generate_title_with_llm(text: str) -> str:
    prompt = (
        "Create a short chat title (3–4 words) summarizing the user message. "
        "Use meaningful words, do not copy it verbatim.\n\n"
        f"Message: {text}"
    )

    try:
        response = chatbot.invoke(
            {"messages": [HumanMessage(content=prompt)]},
            config={"configurable": {"thread_id": "title-gen"}},  # stateless
        )
        title = response['messages'][-1].content.strip()
        if title.lower() == text.lower() or len(title.split()) < 2:
            title = "New Conversation"
        return title
    except Exception:
        return make_title(text)

# -------------------------
# Session state setup
# -------------------------
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = None

if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = retrieve_thread()

# -------------------------
# Sidebar UI
# -------------------------
st.sidebar.title("My Conversations")

if st.sidebar.button("New Chat"):
    st.session_state["thread_id"] = None
    st.session_state["message_history"] = []

st.sidebar.markdown("### Chats")
for thread_id in st.session_state["chat_threads"][::-1]:
    if st.sidebar.button(thread_id):
        st.session_state["thread_id"] = thread_id

        # Load messages from the workflow checkpoints
        state = chatbot.get_state({"configurable": {"thread_id": thread_id}})
        msgs = state.values.get("messages", [])
        temp_messages = []
        for msg in msgs:
            role = "user" if isinstance(msg, HumanMessage) else "assistant"
            temp_messages.append({"role": role, "content": msg.content})
        st.session_state["message_history"] = temp_messages

# -------------------------
# Display conversation
# -------------------------
for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        st.text(message["content"])

# -------------------------
# Chat input
# -------------------------
user_input = st.chat_input("Type here")

if user_input:
    # Auto-create thread if none exists
    if not st.session_state["thread_id"]:
        raw_title = generate_title_with_llm(user_input)
        title = unique_title(make_title(raw_title), st.session_state["chat_threads"])
        st.session_state["thread_id"] = title
        st.session_state["chat_threads"].append(title)
        st.session_state["message_history"] = []

    # Append user message locally
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)


    # Stream assistant response and automatically save in DB
    CONFIG = {"configurable": {"thread_id": st.session_state["thread_id"]}}
    with st.chat_message("assistant"):
        ai_message = st.write_stream(
            chunk.content for chunk, _ in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
            )
        )
    # Append AI response locally
    st.session_state["message_history"].append({"role": "assistant", "content": ai_message})
