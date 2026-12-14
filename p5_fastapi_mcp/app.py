from fastapi import FastAPI
from mcp.server import MCPServer

app = FastAPI(title="FastAPI + MCP")


@app.get("/")
def home():
    return {
        "message": "FastAPI is running"
    }


@app.get("/users/{user_id}")
def get_user(user_id: int):

    return {
        "id": user_id,
        "name": "Pranay"
    }


mcp = MCPServer("FastAPI MCP")


@mcp.tool()
def get_user_tool(user_id: int) -> dict:
    """Get user information."""

    return {
        "id": user_id,
        "name": "Pranay",
        "source": "MCP"
    }