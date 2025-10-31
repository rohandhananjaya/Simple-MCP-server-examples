#!/usr/bin/env python3
"""
MCP Streamable HTTP Server - Modern Approach!
This is the NEW way to do real-time communication with MCP.
"""

import asyncio
from datetime import datetime
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.streamable_http import StreamableHTTPServerTransport
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.responses import HTMLResponse
import json

# Create the server
server = Server("countdown-timer")

# Store active countdowns
active_countdowns = {}

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """List all available tools"""
    return [
        types.Tool(
            name="start_countdown",
            description="Start a countdown timer (1-60 seconds)",
            inputSchema={
                "type": "object",
                "properties": {
                    "seconds": {
                        "type": "number",
                        "description": "Number of seconds to count down from (1-60)"
                    },
                    "name": {
                        "type": "string",
                        "description": "Name for this countdown (e.g., 'pizza', 'homework')"
                    }
                },
                "required": ["seconds", "name"],
            },
        ),
        types.Tool(
            name="get_active_timers",
            description="Get list of all active countdown timers",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        types.Tool(
            name="clear_all_timers",
            description="Clear all countdown timers",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        types.Tool(
            name="get_server_time",
            description="Get the current server time",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
    ]


@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent]:
    """Handle tool execution"""
    
    if name == "start_countdown":
        if not arguments:
            raise ValueError("Missing arguments")
        
        seconds = arguments.get("seconds", 10)
        timer_name = arguments.get("name", "timer")
        
        # Validate
        if seconds < 1 or seconds > 60:
            return [
                types.TextContent(
                    type="text",
                    text="❌ Error: Seconds must be between 1 and 60"
                )
            ]
        
        # Store the countdown
        active_countdowns[timer_name] = {
            "seconds": seconds,
            "started_at": datetime.now().isoformat(),
            "remaining": seconds
        }
        
        return [
            types.TextContent(
                type="text",
                text=f"⏱️  Countdown '{timer_name}' started!\n\n"
                     f"Duration: {seconds} seconds\n"
                     f"Started at: {datetime.now().strftime('%H:%M:%S')}\n\n"
                     f"✅ Timer is now running!"
            )
        ]
    
    elif name == "get_active_timers":
        if not active_countdowns:
            return [
                types.TextContent(
                    type="text",
                    text="📭 No active timers running.\n\nUse 'start_countdown' to create one!"
                )
            ]
        
        timer_list = ["⏱️  Active Timers:\n"]
        for name, info in active_countdowns.items():
            timer_list.append(
                f"  • {name}: {info['seconds']}s (started: {info['started_at'][:19]})"
            )
        
        return [
            types.TextContent(
                type="text",
                text="\n".join(timer_list)
            )
        ]
    
    elif name == "clear_all_timers":
        count = len(active_countdowns)
        active_countdowns.clear()
        return [
            types.TextContent(
                type="text",
                text=f"🗑️  Cleared {count} timer(s)\n\nAll timers have been removed."
            )
        ]
    
    elif name == "get_server_time":
        current_time = datetime.now()
        return [
            types.TextContent(
                type="text",
                text=f"🕐 Server Time:\n\n"
                     f"{current_time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                     f"Active timers: {len(active_countdowns)}"
            )
        ]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


# Create the Streamable HTTP transport
http_transport = StreamableHTTPServerTransport("/message")

# Create Starlette app
async def handle_message(request):
    """Handle incoming MCP messages"""
    return await http_transport(request)

async def home(request):
    """Home page with instructions"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>MCP Streamable HTTP Server</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 900px;
                margin: 0 auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container {
                background: white;
                padding: 40px;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            }
            h1 {
                color: #333;
                border-bottom: 3px solid #667eea;
                padding-bottom: 15px;
            }
            .status {
                background: #4caf50;
                color: white;
                padding: 15px 25px;
                border-radius: 10px;
                display: inline-block;
                font-weight: bold;
                margin: 20px 0;
            }
            .endpoint {
                background: #f0f0f0;
                padding: 20px;
                border-left: 5px solid #667eea;
                margin: 20px 0;
                border-radius: 5px;
                font-family: monospace;
            }
            code {
                background: #fff3cd;
                padding: 3px 8px;
                border-radius: 4px;
                font-family: monospace;
                color: #856404;
            }
            .step {
                background: #e3f2fd;
                padding: 15px;
                margin: 10px 0;
                border-radius: 8px;
                border-left: 4px solid #2196f3;
            }
            .tools {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin: 20px 0;
            }
            .tool {
                background: #f8f9fa;
                padding: 15px;
                border-radius: 8px;
                border: 2px solid #dee2e6;
            }
            .tool h4 {
                margin: 0 0 10px 0;
                color: #495057;
            }
            .new-badge {
                background: #ff6b6b;
                color: white;
                padding: 3px 10px;
                border-radius: 12px;
                font-size: 12px;
                font-weight: bold;
                margin-left: 10px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>⏱️ MCP Streamable HTTP Server <span class="new-badge">NEW!</span></h1>
            
            <div class="status">● SERVER RUNNING</div>
            
            <h2>📍 Connection Details:</h2>
            <div class="endpoint">
                <strong>Endpoint:</strong> http://localhost:8050/message
            </div>
            
            <h2>🚀 How to Connect with MCP Inspector:</h2>
            
            <div class="step">
                <strong>Step 1:</strong> Open a new terminal
            </div>
            
            <div class="step">
                <strong>Step 2:</strong> Run this command:<br>
                <code>npx @modelcontextprotocol/inspector http://localhost:8050/message</code>
            </div>
            
            <div class="step">
                <strong>Step 3:</strong> The Inspector will open in your browser automatically!
            </div>
            
            <h2>🛠️ Available Tools:</h2>
            <div class="tools">
                <div class="tool">
                    <h4>⏱️ start_countdown</h4>
                    <p>Start a timer (1-60 seconds)</p>
                </div>
                <div class="tool">
                    <h4>📋 get_active_timers</h4>
                    <p>View all running timers</p>
                </div>
                <div class="tool">
                    <h4>🗑️ clear_all_timers</h4>
                    <p>Remove all timers</p>
                </div>
                <div class="tool">
                    <h4>🕐 get_server_time</h4>
                    <p>Check server time</p>
                </div>
            </div>
            
            <h2>💡 Why Streamable HTTP?</h2>
            <p>Streamable HTTP is the <strong>modern replacement</strong> for SSE. It provides:</p>
            <ul>
                <li>✅ Better performance and reliability</li>
                <li>✅ Simpler implementation</li>
                <li>✅ Full support in MCP Inspector</li>
                <li>✅ Works with all modern tools</li>
            </ul>
            
            <p style="color: #666; margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
                <strong>Note:</strong> SSE is deprecated. Always use Streamable HTTP for new projects!
            </p>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(html)

app = Starlette(
    routes=[
        Route("/", home),
        Route("/message", handle_message, methods=["POST"]),
    ]
)

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🚀 MCP Streamable HTTP Server Starting...")
    print("="*60)
    print(f"\n📍 Server URL: http://localhost:8050")
    print(f"🔌 Endpoint: http://localhost:8050/message")
    print(f"\n💡 To test with MCP Inspector, run:")
    print(f"   npx @modelcontextprotocol/inspector http://localhost:8050/message")
    print("\n⏱️  Countdown timer ready!")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8050)