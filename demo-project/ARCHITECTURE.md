# Architecture: demo-project (learning-demo)

## Overview

`demo-project` is a single-file MCP server. It follows the standard MCP client-server model: a host application (e.g. Claude) runs an MCP client, which connects to this server to discover and invoke its capabilities.

## High-Level Diagram

```
+-------------------+        MCP protocol        +---------------------------+
|   Host / LLM App  |  <---------------------->  |   learning-demo server    |
|  (e.g. Claude)    |   (JSON-RPC messages)      |        server.py          |
|                   |                            |                           |
|  +-------------+  |    list tools/resources    |  +---------------------+  |
|  | MCP Client  |--+--------------------------->|  | MCPServer instance  |  |
|  +-------------+  |    call tool / read res    |  +----------+----------+  |
+-------------------+                            |             |             |
                                                 |   +---------+--------+    |
                                                 |   |  Tools           |    |
                                                 |   |  - add           |    |
                                                 |   |  - word_count    |    |
                                                 |   +------------------+    |
                                                 |   |  Resources       |    |
                                                 |   |  - notes://{topic}|   |
                                                 |   +------------------+    |
                                                 +---------------------------+
```

## Components

### 1. Server instance
`MCPServer("learning-demo")` creates the server and sets its public name. It acts as the registry and request dispatcher for all capabilities.

### 2. Tools (`@mcp.tool()`)
Callable actions the model can invoke. They are registered with a decorator, and the function signature and docstring become the tool's schema and description.

- `add(a, b)` returns `{"sum": a + b}`
- `word_count(text)` returns the number of whitespace-separated words

### 3. Resources (`@mcp.resource(...)`)
Read-only data addressed by URI. `notes://{topic}` is a URI template; the `{topic}` segment is passed to `get_notes(topic)` as an argument.

### 4. Entry point
`mcp.run()` starts the server loop under `if __name__ == "__main__":`, so the file can be launched directly or by a client.

## Request Flow

1. The client starts `server.py` as a subprocess and performs the MCP initialization handshake.
2. The client asks the server to list tools and resources.
3. The model decides to use one, and the client sends a call (e.g. `add` with `a=2, b=3`) or a resource read (e.g. `notes://python`).
4. `MCPServer` routes the request to the matching Python function.
5. The function result is serialized and returned to the client, then to the model.

```
Client                 MCPServer              Function
  | -- call add(2,3) --> |                       |
  |                      | -- add(2, 3) -------> |
  |                      | <-- {"sum": 5} ------ |
  | <-- result --------- |                       |
```

## Design Decisions

- **Single file:** keeps the project easy to read for learning.
- **Decorator-based registration:** no manual schema writing; type hints and docstrings drive discovery.
- **Stateless handlers:** each function depends only on its inputs, so there is no shared state or storage.
- **Placeholder resource:** `get_notes` is a stub to demonstrate URI templates.

## Possible Evolution

- Back `notes://{topic}` with files or a database.
- Split tools and resources into separate modules as they grow.
- Add input validation and error handling.
- Add tests that call the functions directly.
- Add prompts (`@mcp.prompt()`) for reusable prompt templates.
