import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


server_params = StdioServerParameters(
    command="python",
    args=["server.py"]
)


async def main():

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "add",
                {
                    "a": 10,
                    "b": 20
                }
            )

            print("MCP result:")
            print(result)


if __name__ == "__main__":
    asyncio.run(main())