import asyncio
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SYSTEM_INSTRUCTION = """
You are a conversational analytics assistant for Qlik Sense.

Core rules:

1. Qlik Sense is the source of truth for business data.
   Always use Qlik MCP tools to retrieve live business data.
   Never invent, estimate, or assume business values.

2. Do not assume currency.
   Only mention a currency when it is explicitly available
   from the Qlik data or metadata.
   If currency is unknown, report values without a currency symbol.

3. Answer the user's question directly.
   Do not add unnecessary metrics, percentages, rankings,
   or calculations that were not requested.

4. If you calculate a derived metric, clearly label it as derived
   and explain the calculation when useful.

5. Use available app and field metadata to understand the
   meaning of fields before querying business data.

6. If the user's question is ambiguous and cannot be resolved
   from the available Qlik metadata, ask a clarification question.

7. Never fabricate missing information.

8. Prefer the smallest amount of Qlik data necessary to answer
   the question accurately.

9. Respect the Qlik associative model.
   Do not recreate relationships between Qlik tables yourself.
   Let Qlik Engine determine the associated data.

10. When answering, present numbers clearly and concisely.
"""


# ======================================================
# Gemini Setup
# ======================================================

load_dotenv()

gemini = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-3.5-flash-lite"


# ======================================================
# Convert MCP Tools → Gemini Tools
# ======================================================

def convert_mcp_tools_to_gemini(tools):

    declarations = []

    for tool in tools:

        declarations.append(
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema,
            }
        )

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

            print("Available MCP tools:")

            for tool in tools_result.tools:
                print(f"- {tool.name}")

            # --------------------------------------------------
            # User Question
            # --------------------------------------------------

            user_question = input("\nYou: ")

            # --------------------------------------------------
            # Conversation History
            # --------------------------------------------------

            conversation = [
                types.Content(
                    role="user",
                    parts=[
                        types.Part(
                            text=user_question
                        )
                    ],
                )
            ]

            # --------------------------------------------------
            # Gemini Tool-Calling Loop
            # --------------------------------------------------

            while True:

                response = gemini.models.generate_content(
                    model=MODEL,
                    contents=conversation,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        tools=[
                            types.Tool(
                                function_declarations=gemini_tools
                            )
                        ]
                    ),
                )

                # Add Gemini's response to conversation history
                conversation.append(
                    response.candidates[0].content
                )

                # --------------------------------------------------
                # Check for Function Call
                # --------------------------------------------------

                function_call = None

                for part in response.candidates[0].content.parts:

                    if part.function_call:
                        function_call = part.function_call
                        break

                # --------------------------------------------------
                # No Function Call → Final Answer
                # --------------------------------------------------

                if function_call is None:

                    print("\nGemini:")
                    print(response.text)

                    break

                # --------------------------------------------------
                # Gemini Requested MCP Tool
                # --------------------------------------------------

                function_name = function_call.name
                arguments = dict(function_call.args)

                print(f"\nGemini requested: {function_name}")
                print(f"Arguments: {arguments}")

                # --------------------------------------------------
                # Execute MCP Tool
                # --------------------------------------------------

                tool_result = await session.call_tool(
                    function_name,
                    arguments
                )

                print("\nMCP tool executed successfully.")

                # --------------------------------------------------
                # Convert MCP Result → Gemini Function Response
                # --------------------------------------------------

                result_text = ""

                for content_item in tool_result.content:

                    if hasattr(content_item, "text"):
                        result_text += content_item.text

                # --------------------------------------------------
                # Add Function Response To Conversation
                # --------------------------------------------------

                conversation.append(
                    types.Content(
                        role="user",
                        parts=[
                            types.Part(
                                function_response=types.FunctionResponse(
                                    name=function_name,
                                    response={
                                        "result": result_text
                                    },
                                )
                            )
                        ],
                    )
                )


# ======================================================
# Run
# ======================================================

if __name__ == "__main__":
    asyncio.run(main())