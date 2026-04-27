from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import START, END
from langgraph.graph.state import StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool
from langchain_core.messages import BaseMessage
from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph,START, END
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition
from langchain_core.tools import tool


load_dotenv()

BASE_URL = os.getenv("BASE_URL")
OPENAI_API_KEY = os.getenv("API_KEY")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")

os.environ["LANGSMITH_API_KEY"] = LANGSMITH_API_KEY
os.environ["LANGSMITH_TRACKING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "TestProject"
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY


from langchain_openai import ChatOpenAI, tools
llm = ChatOpenAI(base_url=BASE_URL, api_key=OPENAI_API_KEY)

class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def make_tool_graph():

    @tool
    def add(a:float, b:float):
        """Add two numbers"""
        return a + b


    tool_node = ToolNode([add])
    tools = [add]

    llm_with_tool = llm.bind_tools(tools)

    ## StateGraph


    ## Node Def 
    def tool_calling_llm(state:State):
        return {"messages": [llm_with_tool.invoke(state["messages"])]}


    # Graph
    builder = StateGraph(State)
    builder.add_node("tool_calling_llm", tool_calling_llm)
    builder.add_node("tools", tool_node)

    # Add edges
    builder.add_edge(START, "tool_calling_llm")
    builder.add_conditional_edges(
        "tool_calling_llm",
        tools_condition
    )
    builder.add_edge("tools","tool_calling_llm")

    graph = builder.compile()
    return graph


tool_agent = make_tool_graph()


