# demo-project (learning-demo MCP Server)

A small Model Context Protocol (MCP) server built for learning. It exposes two tools and one resource template that an MCP client (such as Claude) can call.

## Project Structure

```
demo-project/
├── server.py        # MCP server definition (tools + resource)
├── README.md        # This document
├── ARCHITECTURE.md  # Architecture and design overview
└── __pycache__/     # Python bytecode cache (auto-generated)
```

## Requirements

- Python 3.10+
- The `mcp` Python package (provides `mcp.server.mcpserver.MCPServer`)

```bash
pip install mcp
```

## Running the Server

```bash
python server.py
```

The server runs under the name `learning-demo` and starts via `mcp.run()`. It is normally launched by an MCP client, which communicates with it over the transport MCP defaults to (typically stdio).

### Example client configuration

```json
{
  "mcpServers": {
    "learning-demo": {
      "command": "python",
      "args": ["D:\\MCP\\demo-project\\server.py"]
    }
  }
}
```

## Features

### Tools

| Name | Parameters | Returns | Description |
|------|-----------|---------|-------------|
| `add` | `a: int`, `b: int` | `{"sum": int}` | Adds two numbers. |
| `word_count` | `text: str` | `int` | Counts the words in a piece of text (split on whitespace). |

**Examples**

- `add(a=2, b=3)` returns `{"sum": 5}`
- `word_count(text="hello MCP world")` returns `3`

### Resources

| URI Template | Parameters | Returns | Description |
|--------------|-----------|---------|-------------|
| `notes://{topic}` | `topic: str` | `str` | Returns a placeholder study note for the topic. |

**Example**

- `notes://python` returns `Notes about python: (add your content here)`

## Extending the Server

Add a new tool:

```python
@mcp.tool()
def multiply(a: int, b: int) -> dict[str, int]:
    """Multiply two numbers."""
    return {"product": a * b}
```

Replace the placeholder in `get_notes` with real content (a dictionary, files, or a database lookup) to make the resource useful.

## Notes

- Tool and resource descriptions come from the function docstrings, so keep them clear.
- Type hints define the input schema that clients see.
