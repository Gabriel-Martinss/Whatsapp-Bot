from typing import TypedDict

from langgraph.graph import StateGraph, END

from src.services.llm import get_llm
from src.prompts.chat import get_chat_prompt
from langchain_core.output_parsers import StrOutputParser


class AgentState(TypedDict):
    message: str
    response: str


def call_model(state: AgentState):
    """
    Invokes the LLM to generate a response.
    """
    message = state['message']
    
    prompt = get_chat_prompt()
    llm = get_llm()
    chain = prompt | llm | StrOutputParser()
    
    response = chain.invoke({"message": message})
    return {"response": response}


def build_agent():
    """
    Builds the LangGraph agent.
    """
    workflow = StateGraph(AgentState)
    
    workflow.add_node("model", call_model)
    workflow.set_entry_point("model")
    workflow.add_edge("model", END)
    
    return workflow.compile()


chat_agent = build_agent()
