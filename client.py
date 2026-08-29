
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


async def main():

    async with stdio_client(server_params) as (read_stream, write_stream):

        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()

            # Discover tools from MCP server
            tools = await session.list_tools()

            # Convert MCP tools → LLM tools
            llm_tools = []

            for tool in tools.tools:
                llm_tools.append(
                    {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.input_schema,
                    }
                )

            print("\nTools sent to Gemini:")
            print(llm_tools)

            # Give dynamically discovered tools to Gemini
            llm_with_tools = llm.bind_tools(llm_tools)

            # Ask user question
            user_question = "What is 20 + 10, then multiply the result by 5?"

            # Persistent message history
            messages = [
                ("human", user_question)
            ]

            response = llm_with_tools.invoke(messages)

            while response.tool_calls:

                print("\nLLM tool calls:")
                print(response.tool_calls)

                # Keep Gemini's response in the conversation history
                messages.append(response)

                for tool_call in response.tool_calls:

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

                    tool_message = ToolMessage(
                        content=str(result.structured_content),
                        tool_call_id=tool_call["id"],
                    )

                    # Add tool result to conversation history
                    messages.append(tool_message)

                # Ask Gemini what to do next
                response = llm_with_tools.invoke(messages)

            print("\nFinal answer:")
            print(response.content)


if __name__ == "__main__":
    asyncio.run(main())

