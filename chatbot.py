from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Literal,Annotated
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
from langgraph.graph.message import add_messages, BaseMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

model=ChatOllama(model="llama3:8b", base_url="http://localhost:11434")

conn=sqlite3.connect('chatbot_conversations.db',check_same_thread=False)
checkpointer = SqliteSaver(conn)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]

def retrieve_thread():
    config = {}
    all_threads=set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)

def chat_node(state:ChatState) -> ChatState:
    messages=state['messages']
    response=model.invoke(messages)
    return {'messages':[response]}

graph=StateGraph(ChatState)
graph.add_node("chat_node",chat_node)
graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)
# checkpointer = MemorySaver()

workflow=graph.compile(checkpointer=checkpointer)

# config = {"configurable": {"thread_id": "user_123"}}
# while True:
#     user_input=input("user:")
#     if user_input.strip().lower() in ['exit','quit']:
#         break
#     intial_state={'messages':[HumanMessage(content=user_input)]}
#     final_state=workflow.invoke(intial_state,config=config)
#     print("AI:",final_state['messages'][-1].content)
