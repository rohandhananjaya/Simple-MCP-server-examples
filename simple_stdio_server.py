#!/usr/bin/env python3
"""
Simple MCP Calculator Server
Perfect for testing with MCP Inspector!
"""

import asyncio
import json
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio

# Create the server
server = Server("simple-calculator")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """
    List all available tools.
    The Inspector will show these as buttons you can click!
    """
    return [
        types.Tool(
            name="add",
            description="Add two numbers together. Example: 5 + 3 = 8",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number to add"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number to add"
                    },
                },
                "required": ["a", "b"],
            },
        ),
        types.Tool(
            name="subtract",
            description="Subtract second number from first. Example: 10 - 4 = 6",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "Number to subtract from"
                    },
                    "b": {
                        "type": "number",
                        "description": "Number to subtract"
                    },
                },
                "required": ["a", "b"],
            },
        ),
        types.Tool(
            name="multiply",
            description="Multiply two numbers. Example: 6 × 7 = 42",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number"
                    },
                },
                "required": ["a", "b"],
            },
        ),
        types.Tool(
            name="divide",
            description="Divide first number by second. Example: 20 ÷ 4 = 5",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "Number to divide (numerator)"
                    },
                    "b": {
                        "type": "number",
                        "description": "Number to divide by (denominator)"
                    },
                },
                "required": ["a", "b"],
            },
        ),
        types.Tool(
            name="power",
            description="Raise a number to a power. Example: 2³ = 8",
            inputSchema={
                "type": "object",
                "properties": {
                    "base": {
                        "type": "number",
                        "description": "The base number"
                    },
                    "exponent": {
                        "type": "number",
                        "description": "The power to raise to"
                    },
                },
                "required": ["base", "exponent"],
            },
        ),
    ]


@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """
    Handle tool execution.
    When you click a tool in Inspector, this function runs!
    """
    
    if not arguments:
        raise ValueError("Missing arguments")
    
    a = arguments.get("a")
    b = arguments.get("b")
    
    if a is None or b is None:
        raise ValueError("Both 'a' and 'b' are required")
    
    # Perform the calculation
    if name == "add":
        result = a + b
        operation = "+"
        
    elif name == "subtract":
        result = a - b
        operation = "-"
        
    elif name == "multiply":
        result = a * b
        operation = "×"
        
    elif name == "divide":
        if b == 0:
            return [
                types.TextContent(
                    type="text",
                    text="❌ Error: Cannot divide by zero!"
                )
            ]
        result = a / b
        operation = "÷"
    
    elif name == "power":
        base = arguments.get("base")
        exponent = arguments.get("exponent")
        if base is None or exponent is None:
            raise ValueError("Both 'base' and 'exponent' are required")
        result = base ** exponent
        return [
            types.TextContent(
                type="text",
                text=f"🧮 Calculator Result:\n\n{base}^{exponent} = {result}\n\n✅ Calculation complete!"
            )
        ]
        
    else:
        raise ValueError(f"Unknown tool: {name}")
    
    # Return a nice formatted result
    return [
        types.TextContent(
            type="text",
            text=f"🧮 Calculator Result:\n\n{a} {operation} {b} = {result}\n\n✅ Calculation complete!"
        )
    ]


async def main():
    """Run the server using stdio transport"""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="simple-calculator",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())