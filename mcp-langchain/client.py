from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from typing import Annotated
from typing_extensions import TypedDict
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolNode
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import tools_condition

from dotenv import load_dotenv
load_dotenv()

import asyncio



async def main():
    client = MultiServerMCPClient(
        {
            "math":{
                "command": "python",
                "args": ["mathserver.py"], # correct absolute path
                "transport": "stdio",
            },
            "weather":{
                "url": "http://127.0.0.1:8000/mcp",
                "transport": "streamable_http",
            }
        }
    )


    import os
    os.environ["API_KEY"] = os.getenv("OPENAI_API_KEY")

    tools = await client.get_tools()

    model = ChatOpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("OPENAI_API_KEY"))

    llm_with_tools = model.bind_tools(tools)

    class State(TypedDict): # inheriting TypedDict
        messages:Annotated[list, add_messages]



    async def tool_calling_llm(state: State):
        response = await llm_with_tools.ainvoke(state["messages"])
        return {"messages": [response]}
    

    builder = StateGraph(State)
    builder.add_node("tool_calling_llm", tool_calling_llm)
    builder.add_node("tools",ToolNode(tools))

    builder.add_edge(START, "tool_calling_llm")
    builder.add_conditional_edges(
        "tool_calling_llm",
        tools_condition
    )

    builder.add_edge("tools", "tool_calling_llm")

    graph=builder.compile()


    math_response = await graph.ainvoke(
        {"messages": [{"role":"user", "content":"what is (3+4) * 12 ?"}]}
    )

    print("Math Response:", math_response["messages"][-1].content)

    weather_response = await graph.ainvoke(
        {"messages": [{"role":"user", "content":"what is weather of BLR ?"}]}
    )

    print("Weather Response:", weather_response["messages"][-1].content)

asyncio.run(main())