import asyncio
import sys
from pathlib import Path

from ollama import chat

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(Path(__file__).with_name("server.py"))],
    cwd=str(Path(__file__).parent),
)


async def main():

    # Start MCP server
    async with stdio_client(server_params) as (read, write):

        # Create MCP client session
        async with ClientSession(read, write) as session:

            # Initialize MCP connection
            await session.initialize()

            # Get tools from MCP server
            response = await session.list_tools()

            print("\nAvailable MCP tools:")

            for tool in response.tools:
                print("-", tool.name)

            # Convert MCP tools into Ollama tool format
            tools = []

            for tool in response.tools:

                tools.append(
                    {
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description,
                            "parameters": tool.input_schema,
                        },
                    }
                )

            # Ask user
            user_input = input("\nYou: ")

            # Send user request to Ollama
            response = chat(
                model="llama3.2",
                messages=[
                    {
                        "role": "user",
                        "content": user_input,
                    }
                ],
                tools=tools,
            )

            message = response.message

            print("\nLLM response:")

            print(message)

            # Check whether LLM requested a tool
            if message.tool_calls:

                for call in message.tool_calls:

                    tool_name = call.function.name
                    arguments = call.function.arguments

                    print("\nTool selected:", tool_name)
                    print("Arguments:", arguments)

                    # Call MCP tool
                    result = await session.call_tool(
                        tool_name,
                        arguments
                    )

                    print("\nMCP result:")
                    print(result)


if __name__ == "__main__":
    asyncio.run(main())