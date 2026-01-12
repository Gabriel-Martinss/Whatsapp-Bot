from typing import Annotated

from langgraph.graph import StateGraph, END, MessagesState
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langgraph.checkpoint.postgres import PostgresSaver

from psycopg_pool import ConnectionPool

from src.core.config import settings
from src.services.llm import get_llm
from src.services.rag import query_rag
from src.prompts.chat import get_chat_prompt


def call_model(state: MessagesState):
    """
    Invokes the LLM to generate a response.
    """
    messages = state['messages']
    
    # Extract last user message for RAG
    last_message = messages[-1].content if messages else ""
    
    # RAG Retrieval
    docs = query_rag(last_message)
    print(f"DEBUG: Retrieved docs for '{last_message}': {docs}")
    context = "\n".join(docs) if docs else "No relevant context found."
    print(f"DEBUG: Context passed to LLM:\n{context}")
    
    prompt = get_chat_prompt()
    llm = get_llm()
    chain = prompt | llm | StrOutputParser()
    
    # We pass 'messages' (for history) and 'context' (for system prompt)
    response = chain.invoke({"messages": messages, "context": context})
    
    # Return ONLY the new message (LangGraph appends it)
    return {"messages": [response]}


def build_agent():
    """
    Builds the LangGraph agent with persistence.
    """
    workflow = StateGraph(MessagesState)
    
    workflow.add_node("model", call_model)
    workflow.set_entry_point("model")
    workflow.add_edge("model", END)
    
    # We use a connection pool for better performance and thread safety
    pool = ConnectionPool(
        conninfo=settings.POSTGRES_CONNECTION_STRING,
        max_size=20,
        kwargs={"autocommit": True}
    )
    
    # Initialize checkpointer and ensure tables exist
    memory = PostgresSaver(pool)
    memory.setup()
    
    return workflow.compile(checkpointer=memory)


chat_agent = build_agent()
