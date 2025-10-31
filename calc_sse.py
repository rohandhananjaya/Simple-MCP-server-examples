#!/usr/bin/env python3

import asyncio
import json
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.sse import SseServerTransport
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.requests import Request
import uvicorn

server = Server("simple-calculator")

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
