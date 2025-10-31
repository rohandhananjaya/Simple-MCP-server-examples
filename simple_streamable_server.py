#!/usr/bin/env python3
"""
Simple MCP HTTP Server with Streamable HTTP Transport
Test with: npx @modelcontextprotocol/inspector
"""

import json
import asyncio
from mcp.server import Server
from mcp.types import Tool, TextContent
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.responses import StreamingResponse, JSONResponse
from starlette.requests import Request
import uvicorn

# Create MCP server
mcp_server = Server("demo-server")

@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools"""
    return [
        Tool(
            name="greet",
            description="Say hello to someone",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name to greet"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="add",
            description="Add two numbers",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "First number"},
                    "b": {"type": "number", "description": "Second number"}
                },
                "required": ["a", "b"]
            }
        )
    ]

@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls"""
    if name == "greet":
        person_name = arguments.get("name", "World")
        return [TextContent(
            type="text",
            text=f"👋 Hello, {person_name}! Welcome to MCP!"
        )]
    
    elif name == "add":
        a = arguments.get("a", 0)
        b = arguments.get("b", 0)
        result = a + b
        return [TextContent(
            type="text",
            text=f"🧮 {a} + {b} = {result}"
        )]
    
    raise ValueError(f"Unknown tool: {name}")

# Message handling
async def process_message(message: dict) -> dict:
    """Process incoming MCP messages"""
    method = message.get("method")
    
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": message.get("id"),
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
                },
                "serverInfo": {
                    "name": "demo-server",
                    "version": "1.0.0"
                }
            }
        }
    
    elif method == "tools/list":
        tools = await list_tools()
        return {
            "jsonrpc": "2.0",
            "id": message.get("id"),
            "result": {
                "tools": [
                    {
                        "name": tool.name,
                        "description": tool.description,
                        "inputSchema": tool.inputSchema
                    }
                    for tool in tools
                ]
            }
        }
    
    elif method == "tools/call":
        params = message.get("params", {})
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        result = await call_tool(tool_name, arguments)
        
        return {
            "jsonrpc": "2.0",
            "id": message.get("id"),
            "result": {
                "content": [
                    {
                        "type": item.type,
                        "text": item.text
                    }
                    for item in result
                ]
            }
        }
    
    return {
        "jsonrpc": "2.0",
        "id": message.get("id"),
        "error": {
            "code": -32601,
            "message": f"Method not found: {method}"
        }
    }

# HTTP endpoint
async def handle_message(request: Request):
    """Handle POST requests with MCP messages"""
    try:
        body = await request.json()
        print(f"📨 Received: {body.get('method', 'unknown')}")
        
        response = await process_message(body)
        print(f"📤 Sending: {json.dumps(response)[:100]}...")
        
        return JSONResponse(response)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": None,
            "error": {
                "code": -32603,
                "message": str(e)
            }
        }, status_code=500)

# Create Starlette app
app = Starlette(
    routes=[
        Route("/sse", endpoint=handle_message, methods=["POST"]),
        Route("/messages", endpoint=handle_message, methods=["POST"]),
    ]
)

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 MCP Streamable HTTP Server Starting...")
    print("=" * 60)
    print("\n📡 Server URL: http://localhost:8000")
    print("🔌 Endpoint: http://localhost:8000/sse")
    print("\n" + "=" * 60)
    print("📋 TESTING INSTRUCTIONS:")
    print("=" * 60)
    print("\n1. Keep this server running")
    print("2. Open MCP Inspector: npx @modelcontextprotocol/inspector")
    print("3. In Inspector UI:")
    print("   - Transport Type: 'Streamable HTTP'")
    print("   - URL: http://localhost:8000/sse")
    print("   - Connection Type: 'Via Proxy' (or Direct)")
    print("   - Click 'Connect'")
    print("\n4. Test the tools:")
    print("   - greet: { \"name\": \"Alice\" }")
    print("   - add: { \"a\": 5, \"b\": 3 }")
    print("\n" + "=" * 60)
    print("\n⚡ Server ready for connections!\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")