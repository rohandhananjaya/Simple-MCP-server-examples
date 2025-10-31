#!/usr/bin/env python3
"""
MCP HTTP Server with Line-by-Line Streaming Support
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
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
import uvicorn

# Create MCP server
mcp_server = Server("demo-server")

STORY_TEMPLATES = {
    "adventure": [
        "Once upon a time, in a land far away",
        "a brave hero set out on a quest",
        "to find the legendary treasure",
        "After many challenges and battles",
        "the hero finally succeeded",
        "and returned home victorious!",
        "The End. 🎉"
    ],
    "mystery": [
        "It was a dark and stormy night",
        "when Detective Sarah noticed something strange",
        "The clues led to an unexpected place",
        "As she pieced together the evidence",
        "the truth became clear",
        "The case was finally solved!",
        "The End. 🔍"
    ],
    "space": [
        "In the year 2150, humanity reached the stars",
        "Captain Alex discovered a new planet",
        "The planet held ancient secrets",
        "As they explored deeper",
        "they found signs of intelligent life",
        "First contact was made peacefully",
        "The End. 🚀"
    ]
}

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
            name="generate_story",
            description="Generate a story that streams line by line",
            inputSchema={
                "type": "object",
                "properties": {
                    "genre": {
                        "type": "string",
                        "enum": ["adventure", "mystery", "space"],
                        "description": "The genre of the story"
                    },
                    "speed": {
                        "type": "string",
                        "enum": ["slow", "medium", "fast"],
                        "description": "How fast to stream the story",
                        "default": "medium"
                    }
                },
                "required": ["genre"]
            }
        )
    ]

async def stream_story_generator(genre: str, speed: str = "medium", message_id: str = None):
    """Generator that streams story line by line using proper SSE format"""
    
    # Set delay based on speed
    delays = {"slow": 2.0, "medium": 1.0, "fast": 0.5}
    delay = delays.get(speed, 1.0)
    
    # Get the story template
    story_lines = STORY_TEMPLATES.get(genre, STORY_TEMPLATES["adventure"])
    
    accumulated_text = ""
    
    # Stream each line as a separate message event
    for i, line in enumerate(story_lines):
        accumulated_text += line + "\n"
        
        # Create response with ALL text so far
        response = {
            "jsonrpc": "2.0",
            "id": message_id,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": accumulated_text
                    }
                ]
            }
        }
        
        # Use 'message' event type instead of default
        yield f"event: message\ndata: {json.dumps(response)}\n\n"
        print(f"📤 Streamed line {i + 1}/{len(story_lines)}: {line[:30]}... (total chars: {len(accumulated_text)})")
        
        # Wait before sending next line (except after last line)
        if i < len(story_lines) - 1:
            await asyncio.sleep(delay)
    
    # Send endpoint event to signal completion
    yield f"event: endpoint\ndata: {json.dumps({'status': 'complete'})}\n\n"
    print("✅ Story streaming complete")

@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls (non-streaming)"""
    if name == "greet":
        person_name = arguments.get("name", "World")
        return [TextContent(
            type="text",
            text=f"👋 Hello, {person_name}! Welcome to MCP!"
        )]
    
    elif name == "generate_story":
        # This is used for non-streaming requests
        genre = arguments.get("genre", "adventure")
        story_lines = STORY_TEMPLATES.get(genre, STORY_TEMPLATES["adventure"])
        full_story = "\n".join(story_lines)
        
        return [TextContent(
            type="text",
            text=f"📖 Generated {genre} story:\n\n{full_story}"
        )]
    
    raise ValueError(f"Unknown tool: {name}")

# Message handling
async def process_message(message: dict) -> dict:
    """Process incoming MCP messages (non-streaming)"""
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

# HTTP endpoints
async def handle_message(request: Request):
    """Handle POST requests with MCP messages (non-streaming)"""
    try:
        body = await request.json()
        print(f"📨 Received: {body.get('method', 'unknown')}")
        
        response = await process_message(body)
        print(f"📤 Sending response")
        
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

async def handle_streaming_message(request: Request):
    """Handle streaming POST requests"""
    try:
        body = await request.json()
        method = body.get("method")
        message_id = body.get("id")
        
        print(f"📨 Received streaming request: {method}")
        
        # Handle streaming tool calls
        if method == "tools/call":
            params = body.get("params", {})
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            
            if tool_name == "generate_story":
                genre = arguments.get("genre", "adventure")
                speed = arguments.get("speed", "medium")
                
                print(f"🎬 Starting story stream: {genre} at {speed} speed")
                
                return StreamingResponse(
                    stream_story_generator(genre, speed, message_id),
                    media_type="text/event-stream",
                    headers={
                        "Cache-Control": "no-cache",
                        "Connection": "keep-alive",
                    }
                )
        
        # For non-streaming requests, use regular handler
        response = await process_message(body)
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

# Create Starlette app with CORS middleware
app = Starlette(
    routes=[
        Route("/sse", endpoint=handle_streaming_message, methods=["POST"]),
        Route("/messages", endpoint=handle_message, methods=["POST"]),
    ],
    middleware=[
        Middleware(
            CORSMiddleware,
            allow_origins=["*"],  # Allow all origins for testing
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    ]
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
 
 # Use /sse endpoint for streaming responses
 # Use /messages endpoint for regular responses