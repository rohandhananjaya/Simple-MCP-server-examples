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

# --- Sample Resources ---

SAMPLE_RESOURCES = {
    "math://constants": {
        "name": "Math Constants",
        "description": "Common mathematical constants",
        "content": "π (pi) = 3.14159265358979\ne (Euler's number) = 2.71828182845905\nφ (golden ratio) = 1.61803398874989\n√2 = 1.41421356237310"
    },
    "math://formulas": {
        "name": "Math Formulas",
        "description": "Common mathematical formulas",
        "content": "Area of circle: A = πr²\nPythagorean theorem: a² + b² = c²\nQuadratic formula: x = (-b ± √(b²-4ac)) / 2a\nCompound interest: A = P(1 + r/n)^(nt)"
    },
    "math://history": {
        "name": "Calculator History",
        "description": "Recent calculation history",
        "content": "No calculations performed yet. Use the calculator tools to see history here."
    },
}

@server.list_resources()
async def handle_list_resources() -> list[types.Resource]:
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
async def handle_read_resource(uri: str) -> str:
    """Read a specific resource by URI."""
    uri_str = str(uri)
    if uri_str in SAMPLE_RESOURCES:
        return SAMPLE_RESOURCES[uri_str]["content"]
    raise ValueError(f"Unknown resource: {uri_str}")

# --- Sample Prompts ---

@server.list_prompts()
async def handle_list_prompts() -> list[types.Prompt]:
    """List available prompt templates."""
    return [
        types.Prompt(
            name="solve_equation",
            description="Help solve a mathematical equation step by step",
            arguments=[
                types.PromptArgument(
                    name="equation",
                    description="The equation to solve (e.g., '2x + 5 = 15')",
                    required=True,
                ),
            ],
        ),
        types.Prompt(
            name="explain_concept",
            description="Explain a math concept in simple terms",
            arguments=[
                types.PromptArgument(
                    name="concept",
                    description="The math concept to explain (e.g., 'derivatives', 'fractions')",
                    required=True,
                ),
                types.PromptArgument(
                    name="level",
                    description="Explanation level: beginner, intermediate, or advanced",
                    required=False,
                ),
            ],
        ),
        types.Prompt(
            name="unit_conversion",
            description="Convert between units with explanation",
            arguments=[
                types.PromptArgument(
                    name="value",
                    description="The value to convert (e.g., '100 km')",
                    required=True,
                ),
                types.PromptArgument(
                    name="target_unit",
                    description="The unit to convert to (e.g., 'miles')",
                    required=True,
                ),
            ],
        ),
    ]

@server.get_prompt()
async def handle_get_prompt(name: str, arguments: dict | None) -> types.GetPromptResult:
    """Get a specific prompt by name."""
    if name == "solve_equation":
        equation = arguments.get("equation", "x + 1 = 2") if arguments else "x + 1 = 2"
        return types.GetPromptResult(
            description=f"Solve: {equation}",
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"Please solve the following equation step by step, showing all work:\n\n{equation}\n\nProvide the solution and verify it by substituting back.",
                    ),
                ),
            ],
        )
    elif name == "explain_concept":
        concept = arguments.get("concept", "algebra") if arguments else "algebra"
        level = arguments.get("level", "beginner") if arguments else "beginner"
        return types.GetPromptResult(
            description=f"Explain: {concept}",
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"Explain the math concept '{concept}' at a {level} level.\n\nInclude:\n1. A simple definition\n2. Why it's useful\n3. A practical example\n4. Common mistakes to avoid",
                    ),
                ),
            ],
        )
    elif name == "unit_conversion":
        value = arguments.get("value", "1 meter") if arguments else "1 meter"
        target_unit = arguments.get("target_unit", "feet") if arguments else "feet"
        return types.GetPromptResult(
            description=f"Convert {value} to {target_unit}",
            messages=[
                types.PromptMessage(
                    role="user",
                    content=types.TextContent(
                        type="text",
                        text=f"Convert {value} to {target_unit}.\n\nShow the conversion factor, the calculation steps, and the final result.",
                    ),
                ),
            ],
        )
    raise ValueError(f"Unknown prompt: {name}")

# --- Tools ---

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