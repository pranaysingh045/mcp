import anyio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))],
        cwd=str(Path(__file__).parent),
    )

    async with Client(server_params) as client:

        print("Connected to MCP server")

        tools = await client.list_tools()

        print("\nAvailable tools:")

        for tool in tools.tools:
            print("-", tool.name)

        print("\nCalling add...")

        result = await client.call_tool(
            "add",
            {
                "a": 10,
                "b": 20
            }
        )

        print(result)


if __name__ == "__main__":
    anyio.run(main)