from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather_server")

@mcp.tool()
async def get_weather(location:str)->str:
    """Get the weather of given location"""
    return "It's always raining in BLR"

if __name__=="__main__":
    mcp.run(transport="streamable-http")