from mcp.server.fastmcp import FastMCP

mcp = FastMCP("math_server")

@mcp.tool()
def add(a:int, b:int) -> int:
    """Add two numbers"""
    return a + b

@mcp.tool()
def multiply(a:int, b:int) -> int:
    """Multiply two numbers"""
    return a * b

# the transport="stdio" argument tells the server to:
# Use Standard input/output (stdin & stdout) to receive & respond to tool function calls

if __name__ == "__main__":
    mcp.run(transport="stdio")