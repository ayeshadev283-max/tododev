"""
MCP (Model Context Protocol) Server for Todo AI Chatbot
This server exposes tools that can be used by AI models.
"""
import asyncio
from typing import Dict, Any, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

# Import the actual tools implementation
from .tools import task_tools


class ToolCall(BaseModel):
    name: str
    arguments: Dict[str, Any]


class ToolResult(BaseModel):
    result: Dict[str, Any]
    is_error: bool = False


class MCPServer:
    def __init__(self):
        self.tools = {}

    def register_tool(self, name: str, func):
        """Register a tool that can be called by AI models."""
        self.tools[name] = func

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> ToolResult:
        """Call a registered tool with the given arguments."""
        if name not in self.tools:
            return ToolResult(
                result={"error": f"Tool '{name}' not found"},
                is_error=True
            )

        try:
            result = await self.tools[name](**arguments)
            return ToolResult(result=result, is_error=False)
        except Exception as e:
            return ToolResult(
                result={"error": str(e)},
                is_error=True
            )


# Global MCP server instance
mcp_server = MCPServer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("MCP Server starting up...")

    # Register actual tools
    mcp_server.register_tool("add_task", task_tools.add_task)
    mcp_server.register_tool("list_tasks", task_tools.list_tasks)
    mcp_server.register_tool("complete_task", task_tools.complete_task)
    mcp_server.register_tool("delete_task", task_tools.delete_task)
    mcp_server.register_tool("update_task", task_tools.update_task)

    print(f"MCP Server tools registered: {list(mcp_server.tools.keys())}")

    yield

    # Shutdown
    print("MCP Server shutting down...")


app = FastAPI(
    title="Todo AI Chatbot MCP Server",
    description="MCP server for exposing tools to AI models",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    return {"message": "MCP Server for Todo AI Chatbot is running!"}


@app.get("/tools")
async def get_available_tools():
    """Get list of available tools."""
    return {"tools": list(mcp_server.tools.keys())}


@app.post("/call-tool")
async def call_tool(call: ToolCall):
    """Call a specific tool with given arguments."""
    result = await mcp_server.call_tool(call.name, call.arguments)
    if result.is_error:
        raise HTTPException(status_code=400, detail=result.result)
    return result.result


if __name__ == "__main__":
    uvicorn.run(
        "mcp_server.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )