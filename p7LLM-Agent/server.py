from mcp.server import MCPServer


mcp = MCPServer("Calculator MCP")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""

    return a + b


@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract b from a."""

    return a - b


if __name__ == "__main__":
    mcp.run()