
import asyncio

from mcp.server.mcpserver import MCPServer


server = MCPServer("My First MCP Server")


@server.tool()
def add_numbers(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b


@server.tool()
def multiply_numbers(a: int, b: int) -> int:
    """Multiply two positive numbers together."""
    if a <= 0 or b <= 0:
        raise ValueError("Both numbers must be positive.")

    return a * b


async def main():
    await server.run_stdio_async()


if __name__ == "__main__":
    asyncio.run(main())

