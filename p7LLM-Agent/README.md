# Ollama + MCP Calculator Agent

## Architecture

```mermaid
flowchart LR
    User[User input]

    subgraph AgentRuntime[Agent runtime: agent.py]
        Agent[Agent CLI]
        Session[MCP ClientSession]
        Adapter[Convert MCP tool schemas to Ollama format]
    end

    subgraph LocalServices[Local services]
        OllamaClient[Ollama Python client]
        OllamaService[Ollama service]
        Model[llama3.2 model]
    end

    subgraph MCPProcess[MCP subprocess: server.py]
        Server[MCPServer]
        Add[add(a, b)]
        Subtract[subtract(a, b)]
    end

    User -->|prompt| Agent
    Agent --> Session
    Session -->|stdio / JSON-RPC| Server
    Server -->|advertises tools| Session
    Session --> Adapter
    Agent -->|user prompt| OllamaClient
    Adapter -->|tool definitions + prompt| OllamaClient
    OllamaClient -->|local API request| OllamaService
    OllamaService --> Model
    Model --> OllamaService
    OllamaService -->|chat response / tool call| OllamaClient
    OllamaClient -->|tool-call request| Agent
    Agent -->|tool name + arguments| Session
    Session -->|tools/call over stdio| Server
    Server --> Add
    Server --> Subtract
    Add -->|tool result| Session
    Subtract -->|tool result| Session
    Session --> Agent
    Agent -->|prints response and tool result| User

    subgraph Utilities[Standalone demo scripts]
        DirectClient["client.py / client-old.py<br/>Direct MCP tool-call or listing demo"]
        OllamaTest["test_ollama.py<br/>Direct Ollama chat test"]
        OldAgent["agent-old.py<br/>Earlier agent example"]
    end

    DirectClient -. launches server.py .-> Server
    OllamaTest -. calls local model .-> OllamaService
    OldAgent -. earlier agent flow .-> Server
```

## Runtime flow

1. Run `agent.py`; it starts `server.py` as a child process using stdio.
2. The agent initializes an MCP session and reads the available tool names and schemas.
3. The Ollama client sends the user prompt and tool definitions to the local `llama3.2` model.
4. If the model requests a tool, the agent invokes it through the MCP session.
5. The MCP server runs `add` or `subtract`, and the agent prints the tool result.

The Ollama service must be running locally and the `llama3.2` model must be available. The separate scripts are demonstrations and are not required by the main `agent.py` flow.
