#!/usr/bin/env python3
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.sse import SseServerTransport
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.requests import Request
import uvicorn

server = Server("simple-calculator")

# --- Sample Resources ---

SAMPLE_RESOURCES = {
    "calc://history": {
        "name": "Calculation History",
        "description": "Recent calculations performed by the server",
        "content": "No calculations performed yet. Use the calculator tools to build history."
    },
    "calc://help": {
        "name": "Calculator Help",
        "description": "Help guide for using the calculator",
        "content": "Available operations:\n- add: Add two numbers (a + b)\n- subtract: Subtract b from a (a - b)\n- multiply: Multiply two numbers (a × b)\n- divide: Divide a by b (a ÷ b)\n\nAll operations require two numeric arguments: 'a' and 'b'."
    },
    "calc://tips": {
        "name": "Math Tips",
        "description": "Useful math tips and tricks",
        "content": "Quick Math Tips:\n1. To multiply by 5: multiply by 10, then divide by 2\n2. To square a number ending in 5: multiply (tens digit) × (tens digit + 1), append 25\n3. To check divisibility by 3: sum the digits, if divisible by 3 then so is the number\n4. Percentage trick: x% of y = y% of x (e.g., 8% of 50 = 50% of 8 = 4)"
    },
}

@server.list_resources()
async def list_resources():
    """List available resources."""
    return [
        types.Resource(
            uri=uri,
            name=info["name"],
            description=info["description"],
            mimeType="text/plain",
        )
        for uri, info in SAMPLE_RESOURCES.items()
    ]

@server.read_resource()
async def read_resource(uri: str) -> str:
    """Read a specific resource."""
    uri_str = str(uri)
    if uri_str in SAMPLE_RESOURCES:
        return SAMPLE_RESOURCES[uri_str]["content"]
    raise ValueError(f"Unknown resource: {uri_str}")

# --- Sample Prompts ---

@server.list_prompts()
async def list_prompts():
    """List available prompt templates."""
    return [
        types.Prompt(
            name="calculate_expression",
            description="Break down and calculate a complex math expression",
            arguments=[
                types.PromptArgument(
                    name="expression",
                    description="The math expression to evaluate (e.g., '(5 + 3) * 2 - 4')",
                    required=True,
                ),
            ],
        ),
        types.Prompt(
            name="math_quiz",
            description="Generate a math quiz with questions at a given difficulty",
            arguments=[
                types.PromptArgument(
                    name="difficulty",
                    description="Difficulty level: easy, medium, or hard",
                    required=True,
                ),
                types.PromptArgument(
                    name="num_questions",
                    description="Number of questions (default: 5)",
                    required=False,
                ),
            ],
        ),
        types.Prompt(
            name="word_problem",
            description="Create a word problem from a mathematical operation",
            arguments=[
                types.PromptArgument(
                    name="operation",
                    description="The operation: add, subtract, multiply, or divide",
                    required=True,
                ),
                types.PromptArgument(
                    name="context",
                    description="Real-world context (e.g., 'shopping', 'cooking', 'travel')",
                    required=False,
                ),
            ],
        ),
    ]

@server.get_prompt()
async def get_prompt(name: str, arguments: dict | None) -> types.GetPromptResult:
    """Get a specific prompt."""
    if name == "calculate_expression":
        expression = arguments.get("expression", "1 + 1") if arguments else "1 + 1"
        return types.GetPromptResult(
            description=f"Calculate: {expression}",
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"Break down and calculate this expression step by step using the calculator tools:\n\n{expression}\n\nShow each intermediate step and the final result.",
                    ),
                ),
            ],
        )
    elif name == "math_quiz":
        difficulty = arguments.get("difficulty", "easy") if arguments else "easy"
        num_questions = arguments.get("num_questions", "5") if arguments else "5"
        return types.GetPromptResult(
            description=f"Math quiz ({difficulty})",
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"Generate a {difficulty} math quiz with {num_questions} questions. For each question:\n1. State the problem\n2. Use the calculator tools to find the answer\n3. Provide a brief explanation",
                    ),
                ),
            ],
        )
    elif name == "word_problem":
        operation = arguments.get("operation", "add") if arguments else "add"
        context = arguments.get("context", "everyday life") if arguments else "everyday life"
        return types.GetPromptResult(
            description=f"Word problem ({operation})",
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"Create a real-world word problem about '{context}' that uses {operation}ition. Then solve it step by step using the calculator tools.",
                    ),
                ),
            ],
        )
    raise ValueError(f"Unknown prompt: {name}")

# --- Tools ---

@server.list_tools()
async def list_tools():
    return [
        types.Tool(
            name="add",
            description="Add two numbers together. Example: 5 + 3 = 8",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "First number to add"},
                    "b": {"type": "number", "description": "Second number to add"},
                },
                "required": ["a", "b"],
            },
        ),
        # ... other tools same as you had ...
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict | None):
    if not arguments:
        raise ValueError("Missing arguments")
    # replicate your logic for add/subtract etc.
    # e.g.:
    if name == "add":
        a = arguments["a"]
        b = arguments["b"]
        result = a + b
        return [
            types.TextContent(
                type="text",
                text=f"🧮 Calculator Result:\n\n{a} + {b} = {result}\n\n✅ Calculation complete!"
            )
        ]
    # ... other cases ...
    raise ValueError(f"Unknown tool: {name}")

# Create SSE transport
transport = SseServerTransport("/messages")

async def endpoint_sse(request: Request):
    async with transport.connect_sse(request.scope, request.receive, request._send) as (in_stream, out_stream):
        await server.run(
            in_stream,
            out_stream,
            InitializationOptions(
                server_name="simple-calculator",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

app = Starlette(
    debug=True,
    routes=[
        Route("/sse", endpoint=endpoint_sse, methods=["GET"]),
        Mount("/messages", app=transport.handle_post_message),
    ],
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
