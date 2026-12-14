from mcp.server.mcpserver import MCPServer

mcp = MCPServer("learning-demo")

@mcp.tool()
def add(a: int, b: int) -> dict[str,int]:
    """Add two numbers."""
    return {"sum": a + b}

@mcp.tool()
def word_count(text: str) -> int:
    """Count the words in a piece of text."""
    return len(text.split())

@mcp.resource("notes://{topic}")
def get_notes(topic: str) -> str:
    """Return study notes for a topic."""
    return f"Notes about {topic}: (add your content here)"

if __name__ == "__main__":
    mcp.run()