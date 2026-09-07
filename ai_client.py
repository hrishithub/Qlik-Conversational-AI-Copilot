import asyncio
import os
import sys

from dotenv import load_dotenv
from google import genai

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# ======================================================
# Gemini Setup
# ======================================================

load_dotenv()

gemini = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# ======================================================
# Convert MCP Tools → Gemini Tools
# ======================================================

def convert_mcp_tools_to_gemini(tools):

    declarations = []

    for tool in tools:

        declarations.append({
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema
        })

    return declarations


# ======================================================
# Main
# ======================================================

async def main():

    # --------------------------------------------------
    # Start MCP Server
    # --------------------------------------------------

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
    )

    # --------------------------------------------------
    # Connect to MCP Server
    # --------------------------------------------------

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # MCP handshake
            await session.initialize()

            # --------------------------------------------------
            # Get MCP Tools
            # --------------------------------------------------

            tools_result = await session.list_tools()

            gemini_tools = convert_mcp_tools_to_gemini(
                tools_result.tools
            )

            # --------------------------------------------------
            # Ask Gemini
            # --------------------------------------------------

            response = gemini.models.generate_content(
                model="gemini-3.6-flash",
                contents="What Qlik applications are available?",
                config={
                    "tools": [
                        {
                            "function_declarations": gemini_tools
                        }
                    ]
                }
            )

            # --------------------------------------------------
            # Check Gemini Response
            # --------------------------------------------------

            part = response.candidates[0].content.parts[0]

            if part.function_call:

                function_name = part.function_call.name
                arguments = dict(part.function_call.args)

                print("Gemini requested:", function_name)
                print("Arguments:", arguments)

                # --------------------------------------------------
                # Execute MCP Tool
                # --------------------------------------------------

                tool_result = await session.call_tool(
                    function_name,
                    arguments
                )

                print("\nMCP tool result:")
                print(tool_result)


# ======================================================
# Run
# ======================================================

if __name__ == "__main__":
    asyncio.run(main())