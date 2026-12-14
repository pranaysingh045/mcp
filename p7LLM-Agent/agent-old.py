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

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Get MCP tools
            response = await session.list_tools()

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

            print("MCP tools available:")

            for tool in tools:
                print(
                    "-",
                    tool["function"]["name"]
                )

            # Ask user
            user_message = input("\nYou: ")

            messages = [
                {
                    "role": "user",
                    "content": user_message
                }
            ]

            # Send request to Ollama
            response = chat(
                model="llama3.2",
                messages=messages,
                tools=tools
            )

            assistant_message = response.message

            print("\nLLM response:")

            if assistant_message.content:
                print(
                    assistant_message.content
                )

            # Check whether LLM requested a tool
            if assistant_message.tool_calls:

                for call in assistant_message.tool_calls:

                    tool_name = call.function.name

                    arguments = call.function.arguments

                    print(
                        f"\nLLM wants to call: {tool_name}"
                    )

                    print(
                        "Arguments:",
                        arguments
                    )

                    # Call MCP tool
                    result = await session.call_tool(
                        tool_name,
                        arguments
                    )

                    print(
                        "\nMCP result:"
                    )

                    print(result)


if __name__ == "__main__":
    asyncio.run(main())