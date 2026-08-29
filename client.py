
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


async def execute_tool_call(session, tool_call):
    """Execute one Gemini tool call through MCP."""

    tool_name = tool_call["name"]
    arguments = tool_call["args"]

    print("\nCalling MCP tool:")
    print("Tool:", tool_name)
    print("Arguments:", arguments)

    result = await session.call_tool(
        tool_name,
        arguments=arguments,
    )

    print("\nMCP result:")
    print(result)

    # Extract text from all MCP content items
    if result.content:
        content_parts = []

        for item in result.content:
            if hasattr(item, "text"):
                content_parts.append(item.text)

        content = "\n".join(content_parts)

    else:
        content = "The MCP tool returned no data."

    if result.is_error:
        content = f"MCP tool error: {content}"

    print("\nTool result sent back to Gemini:")
    print(content)

    return ToolMessage(
        content=content,
        tool_call_id=tool_call["id"],
    )


async def run_agent(session, llm_with_tools, user_question):
    """Run the Gemini + MCP agent loop."""

    messages = [
        ("human", user_question)
    ]

    response = llm_with_tools.invoke(messages)

    while response.tool_calls:

        print("\nLLM tool calls:")
        print(response.tool_calls)

        # Keep Gemini's response in conversation history
        messages.append(response)

        # Execute all requested tools
        for tool_call in response.tool_calls:

            tool_message = await execute_tool_call(
                session,
                tool_call,
            )

            messages.append(tool_message)

        # Ask Gemini what to do next
        response = llm_with_tools.invoke(messages)

    return response


async def main():

    async with stdio_client(server_params) as (read_stream, write_stream):

        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()

            # Discover tools from MCP server
            llm_tools = await discover_tools(session)

            print("\nTools sent to Gemini:")
            print(llm_tools)

            # Give dynamically discovered tools to Gemini
            llm_with_tools = llm.bind_tools(llm_tools)

            # Interactive agent loop
            while True:

                user_question = input("\nAsk the agent: ")

                if user_question.lower() in {"exit", "quit"}:
                    print("\nGoodbye!")
                    break

                response = await run_agent(
                    session,
                    llm_with_tools,
                    user_question,
                )

                print("\nFinal answer:")

                if isinstance(response.content, list) and response.content:
                    print(response.content[0]["text"])
                else:
                    print(response.text)


if __name__ == "__main__":
    asyncio.run(main())

