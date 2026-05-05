# Simple MCP Server Examples

A collection of simple [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server implementations in Python, demonstrating different transport mechanisms: **STDIO**, **SSE (Server-Sent Events)**, and **Streamable HTTP**.

These examples are designed for learning and experimentation with the MCP protocol.

---

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Server Examples](#server-examples)
  - [1. STDIO Server](#1-stdio-server)
  - [2. SSE Server](#2-sse-server)
  - [3. Streamable HTTP Server](#3-streamable-http-server)
- [Testing with MCP Inspector](#testing-with-mcp-inspector)
- [HTML Test Client](#html-test-client)
- [Project Structure](#project-structure)

---

## Overview

| Server | Transport | Port | Description |
|--------|-----------|------|-------------|
| `simple_stdio_server.py` | STDIO | — | Calculator server using standard input/output |
| `simple_sse_server.py` | SSE | 8000 | Calculator server using Server-Sent Events |
| `simple_streamable_server.py` | HTTP + SSE | 8000 | Story generator with line-by-line streaming |

---

## Prerequisites

- Python 3.10+
- Node.js (for MCP Inspector)
- pip

---

## Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/<your-username>/simple-mcp-server-examples.git
   cd simple-mcp-server-examples
   ```

2. **Create and activate a virtual environment:**

   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

---

## Server Examples

### 1. STDIO Server

A simple calculator MCP server that communicates over standard input/output.

**Tools available:** `add`, `subtract`, `multiply`, `divide`, `power`

**Run:**

```bash
python simple_stdio_server.py
```

**Test with MCP Inspector:**

```bash
npx @modelcontextprotocol/inspector python simple_stdio_server.py
```

---

### 2. SSE Server

A calculator MCP server using the SSE (Server-Sent Events) transport over HTTP.

**Tools available:** `add` (extendable to other operations)

**Run:**

```bash
python simple_sse_server.py
```

The server starts on `http://localhost:8000` with the following endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sse` | GET | SSE connection endpoint |
| `/messages` | POST | Message handling endpoint |

**Test with MCP Inspector:**

```bash
npx @modelcontextprotocol/inspector http://localhost:8000/sse
```

---

### 3. Streamable HTTP Server

An HTTP server that demonstrates line-by-line streaming responses using SSE. Includes a story generator that streams text progressively.

**Tools available:** `greet`, `generate_story`

**Story genres:** `adventure`, `mystery`, `space`  
**Streaming speeds:** `slow` (2s), `medium` (1s), `fast` (0.5s)

**Run:**

```bash
python simple_streamable_server.py
```

The server starts on `http://localhost:8000` with the following endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sse` | POST | Streaming responses (SSE) |
| `/messages` | POST | Regular JSON-RPC responses |

---

## Testing with MCP Inspector

The [MCP Inspector](https://github.com/modelcontextprotocol/inspector) is the official testing tool for MCP servers.

**Install globally (optional):**

```bash
npm install -g @modelcontextprotocol/inspector
```

**Run the inspector:**

```bash
# Launch inspector UI
npx @modelcontextprotocol/inspector

# Connect directly to an SSE server
npx @modelcontextprotocol/inspector http://localhost:8000/sse

# Connect to a STDIO server
npx @modelcontextprotocol/inspector python simple_stdio_server.py
```

---

## HTML Test Client

The `stream_test.html` file provides a browser-based client for testing the Streamable HTTP server's story generation with real-time streaming output.

**Usage:**

1. Start the streamable server: `python simple_streamable_server.py`
2. Open `stream_test.html` in a browser
3. Select a genre and speed, then click to generate a story

---

## Project Structure

```
.
├── simple_stdio_server.py      # MCP server using STDIO transport
├── simple_sse_server.py        # MCP server using SSE transport
├── simple_streamable_server.py # MCP server with HTTP streaming
├── stream_test.html            # Browser client for streaming tests
├── requirements.txt            # Python dependencies
└── README.md
```

---

## License

This project is open source and available under the [MIT License](LICENSE).