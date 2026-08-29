
import asyncio

from dotenv import load_dotenv

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import ToolMessage


load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="models/gemini-3.5-flash-lite",
    temperature=0,
)


server_params = StdioServerParameters(
    command="uv",
    args=["run", "python", "server.py"],
)

async def discover_tools(session):
    """Discover tools from the MCP server and convert them for Gemini."""

    tools = await session.list_tools()

    llm_tools = []

    for tool in tools.tools:
        llm_tools.append(
            {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.input_schema,
            }
        )

    return llm_tools

async def main():

    async with stdio_client(server_params) as (read_stream, write_stream):

        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()

            llm_tools = await discover_tools(session)

            print("\nTools sent to Gemini:")
            print(llm_tools)

            # Give dynamically discovered tools to Gemini
            llm_with_tools = llm.bind_tools(llm_tools)

            # Ask user question
            user_question = input("\nAsk the agent: ")

            # Persistent message history
            messages = [
                ("human", user_question)
            ]

            # First Gemini response
            response = llm_with_tools.invoke(messages)

            # Real agent loop
            while response.tool_calls:

                print("\nLLM tool calls:")
                print(response.tool_calls)

                # Keep Gemini's response in conversation history
                messages.append(response)

                # Execute all requested tool calls
                for tool_call in response.tool_calls:

                    tool_name = tool_call["name"]
                    arguments = tool_call["args"]

                    print("\nCalling MCP tool:")
                    print("Tool:", tool_name)
                    print("Arguments:", arguments)

                    # Call MCP server
                    result = await session.call_tool(
                        tool_name,
                        arguments=arguments,
                    )

                    print("\nMCP result:")
                    print(result)

                    # Handle MCP result
                    if result.is_error:
                        content = result.content[0].text
                    else:
                        content = str(result.structured_content)

                    # Convert MCP result → ToolMessage
                    tool_message = ToolMessage(
                        content=content,
                        tool_call_id=tool_call["id"],
                    )

                    # Add tool result to conversation history
                    messages.append(tool_message)

                # Ask Gemini what to do next
                response = llm_with_tools.invoke(messages)

            # No more tool calls → final answer
            print("\nFinal answer:")

            if isinstance(response.content, list) and response.content:
                print(response.content[0]["text"])
            else:
                print(response.text)


if __name__ == "__main__":
    asyncio.run(main())

