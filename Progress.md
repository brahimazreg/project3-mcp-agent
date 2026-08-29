# Project 3 — MCP Tool Agent

## Current Progress

### Completed

* Created `project3-mcp-agent` using `uv`.
* Created and activated the `.venv`.
* Installed MCP SDK and verified it works with:

  ```powershell
  uv run python -c "import mcp; print(mcp.__file__)"
  ```
* Discovered that MCP 2.x uses `MCPServer` instead of the old `FastMCP`.
* Created `server.py` using `MCPServer`.
* Created an MCP server with two tools:

  * `add_numbers(a, b)`
  * `multiply_numbers(a, b)`
* Created `client.py` using:

  * `ClientSession`
  * `StdioServerParameters`
  * `stdio_client`
  * Gemini through LangChain
* Learned that:

  ```python
  tools = await session.list_tools()
  ```

  allows the client to discover tools from the MCP server.
* Learned that:

  ```python
  llm_with_tools = llm.bind_tools(llm_tools)
  ```

  gives the discovered MCP tools to Gemini.
* Gemini can choose the appropriate tool based on the user's question.
* Learned that:

  ```python
  result = await session.call_tool(
      tool_name,
      arguments=arguments,
  )
  ```

  executes the tool selected by Gemini through MCP.
* Sent the MCP result back to Gemini using `ToolMessage`.
* Verified the complete flow:

  ```text
  User
    ↓
  Gemini
    ↓
  Tool selection
    ↓
  MCP Client
    ↓
  MCP Server
    ↓
  Python Tool
    ↓
  Result
    ↓
  Gemini
    ↓
  Final Answer
  ```
* Tested successfully:

  * `20 + 10 → add_numbers → 30`
  * `20 * 10 → multiply_numbers → 200`

## Important Concepts I Understand

### MCP is not the tool

MCP is a protocol/standard for communication between MCP clients and MCP servers.

```text
MCP
├── MCP Client
└── MCP Server
      ├── add_numbers
      └── multiply_numbers
```

### Current architecture

```text
User
 ↓
LLM / Gemini
 ↓
MCP Client
 ↓
MCP Server
 ├── add_numbers
 └── multiply_numbers
```

The MCP server is the source of truth for available tools.

The client discovers them dynamically instead of hardcoding each tool.

## Current Limitation

The client currently handles the tool-calling flow, but we have only started building the real agent loop.

We previously used:

```python
response.tool_calls[0]
```

and changed it to:

```python
for tool_call in response.tool_calls:
```

We now need to support multiple rounds of tool calling.

## Next Step — Step 2D

Build the **real Agent Loop** using message history and:

```python
while response.tool_calls:
```

Desired behavior:

```text
User
 ↓
Gemini
 ↓
Tool call
 ↓
MCP
 ↓
Tool result
 ↓
Gemini
 ↓
Another tool call?
 ├── YES → MCP → result → Gemini
 └── NO → final answer
```

### Test question for tomorrow

```text
What is 20 + 10, then multiply the result by 5?
```

Expected flow:

```text
add_numbers(20, 10)
        ↓
       30
        ↓
multiply_numbers(30, 5)
        ↓
      150
```

Expected final answer:

```text
150
```

## Tomorrow's Starting Point

**Next: Step 2D — Build the real MCP Agent Loop with message history.**
