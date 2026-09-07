import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("MCP connected!")

            tools = await session.list_tools()

            print("Tools:")
            for tool in tools.tools:
                print("-", tool.name)

            result = await session.call_tool(
                "get_apps",
                {}
            )

            print("\nTool result:")
            print(result)


if __name__ == "__main__":
    asyncio.run(main())