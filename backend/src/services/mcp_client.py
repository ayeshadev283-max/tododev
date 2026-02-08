import json
import requests
from typing import Dict, Any, Optional
from ..config.settings import settings


class MCPTaskClient:
    """
    Client to communicate with the MCP server for task operations.
    This replaces direct database access with HTTP calls to the MCP server.
    """

    def __init__(self, mcp_server_url: str = None):
        self.mcp_server_url = mcp_server_url or settings.mcp_server_url

    def _call_mcp_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make an HTTP call to the MCP server to execute a tool.
        """
        url = f"{self.mcp_server_url}/call-tool"

        payload = {
            "name": tool_name,
            "arguments": arguments
        }

        try:
            response = requests.post(url, json=payload, timeout=30)

            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "error": f"MCP server returned status {response.status_code}: {response.text}",
                    "message": f"Sorry, I couldn't perform that action. Server returned error: {response.status_code}"
                }
        except requests.exceptions.RequestException as e:
            return {
                "error": f"Failed to connect to MCP server: {str(e)}",
                "message": f"Sorry, I'm having trouble connecting to the task service right now: {str(e)}"
            }

    def add_task(self, user_id: str, title: str, description: Optional[str] = None) -> Dict[str, Any]:
        """
        Call the add_task tool on the MCP server.
        """
        arguments = {
            "user_id": user_id,
            "title": title,
            "description": description
        }
        return self._call_mcp_tool("add_task", arguments)

    def list_tasks(self, user_id: str, status: Optional[str] = None) -> Dict[str, Any]:
        """
        Call the list_tasks tool on the MCP server.
        """
        arguments = {
            "user_id": user_id,
            "status": status
        }
        return self._call_mcp_tool("list_tasks", arguments)

    def complete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """
        Call the complete_task tool on the MCP server.
        """
        arguments = {
            "user_id": user_id,
            "task_id": task_id
        }
        return self._call_mcp_tool("complete_task", arguments)

    def delete_task(self, user_id: str, task_id: int) -> Dict[str, Any]:
        """
        Call the delete_task tool on the MCP server.
        """
        arguments = {
            "user_id": user_id,
            "task_id": task_id
        }
        return self._call_mcp_tool("delete_task", arguments)

    def update_task(self, user_id: str, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> Dict[str, Any]:
        """
        Call the update_task tool on the MCP server.
        """
        arguments = {
            "user_id": user_id,
            "task_id": task_id,
            "title": title,
            "description": description
        }
        return self._call_mcp_tool("update_task", arguments)