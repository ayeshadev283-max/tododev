import json
import cohere
import requests
from typing import Dict, Any, List
from sqlmodel import Session
from ..config.settings import settings


class MCPTaskTools:
    """
    MCP Tools for task operations that can be called by the AI agent.
    This connects to the MCP server to perform task operations.
    """

    def __init__(self):
        self.mcp_server_url = settings.mcp_server_url

    def _call_mcp_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Call an MCP tool via the MCP server."""
        try:
            response = requests.post(
                f"{self.mcp_server_url}/call-tool",
                json={
                    "name": tool_name,
                    "arguments": kwargs
                },
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"MCP tool call failed: {response.text}"}
        except Exception as e:
            return {"error": f"Failed to call MCP tool: {str(e)}"}


class CohereTodoAgent:
    """
    Cohere-based AI agent for handling todo management through natural language.
    """

    def __init__(self, session: Session):
        self.client = cohere.Client(api_key=settings.cohere_api_key)
        self.tools = MCPTaskTools()

    def process_message(self, user_id: str, message: str, conversation_history: List[Dict[str, str]] = None) -> tuple[str, list]:
        """
        Process a user message and return a Cohere-generated response and tool calls.
        Returns:
            tuple: (response_text, tool_calls_list)
        """
        # Prepare the conversation history for the AI
        chat_history = []

        # Add conversation history if available
        if conversation_history:
            for msg in conversation_history:
                role = "USER" if msg["role"] == "user" else "CHATBOT"
                chat_history.append({
                    "role": role,
                    "message": msg["content"]
                })

        # Define the tools that the AI can use
        tools = [
            {
                "name": "add_task",
                "description": "Create a new task",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user ID", "required": True},
                    "title": {"type": "str", "description": "The task title", "required": True},
                    "description": {"type": "str", "description": "The task description", "required": False}
                }
            },
            {
                "name": "list_tasks",
                "description": "Retrieve tasks with optional status filter",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user ID", "required": True},
                    "status": {"type": "str", "description": "Filter by status: 'all', 'pending', 'completed'", "required": False}
                }
            },
            {
                "name": "complete_task",
                "description": "Mark a task as complete",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user ID", "required": True},
                    "task_id": {"type": "int", "description": "The task ID to complete", "required": True}
                }
            },
            {
                "name": "delete_task",
                "description": "Remove a task",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user ID", "required": True},
                    "task_id": {"type": "int", "description": "The task ID to delete", "required": True}
                }
            },
            {
                "name": "update_task",
                "description": "Update task title or description",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user ID", "required": True},
                    "task_id": {"type": "int", "description": "The task ID to update", "required": True},
                    "title": {"type": "str", "description": "The new task title", "required": False},
                    "description": {"type": "str", "description": "The new task description", "required": False}
                }
            }
        ]

        try:
            # Track the tool calls that were executed
            executed_tool_calls = []

            # Call the Cohere API with the tools using the specified model from settings
            model = settings.cohere_generation_model if settings.cohere_generation_model else 'command-r-plus-08-2024'

            # Using the newer Cohere chat API with proper tool calling
            response = self.client.chat(
                message=message,
                chat_history=chat_history,
                tools=tools,
                model=model,
                preamble="You are a helpful todo management assistant. You can create, list, update, and delete tasks. Use the available tools to perform these operations. Always respond in a friendly and helpful manner. Remember the conversation context and maintain continuity across interactions.",
            )

            # Process tool calls if any
            tool_calls = getattr(response, 'tool_calls', [])

            if tool_calls and len(tool_calls) > 0:
                print(f"Found {len(tool_calls)} tool calls")

                # Collect tool results to feed back to the AI for proper formatting
                tool_results = []

                # Execute the tool calls
                for tool_call in tool_calls:
                    function_name = tool_call.name
                    function_args = tool_call.parameters.copy() if hasattr(tool_call, 'parameters') else {}

                    # Ensure user_id is passed to all function calls
                    function_args["user_id"] = user_id

                    # Execute the appropriate function via MCP
                    if function_name in ["add_task", "list_tasks", "complete_task", "delete_task", "update_task"]:
                        result = self.tools._call_mcp_tool(function_name, **function_args)
                    else:
                        result = {"error": f"Unknown function: {function_name}"}

                    # Record the tool call for the response
                    executed_tool_calls.append({
                        "name": function_name,
                        "arguments": function_args,
                        "result": result
                    })

                    # Add the tool result to the collection for AI to process
                    tool_results.append({
                        "call": {"name": function_name, "parameters": function_args},
                        "outputs": [result]
                    })

                    print(f"Executed tool {function_name} with result: {result}")

                # Make a follow-up call to Cohere with the tool results so AI can format the response
                followup_response = self.client.chat(
                    message=message,  # Original message for context
                    chat_history=chat_history,
                    tools=tools,
                    tool_results=tool_results,  # Pass the tool results back to AI
                    model=model,
                    preamble="You are a helpful todo management assistant. You can create, list, update, and delete tasks. Use the available tools to perform these operations. Always respond in a friendly and helpful manner. Remember the conversation context and maintain continuity across interactions.",
                )

                # Return the properly formatted response from AI and the executed tool calls
                return followup_response.text, executed_tool_calls
            else:
                print(f"No tool calls found in response. Response text: {response.text}")
                # If no tools were called, return the direct response with empty tool calls
                return response.text, []

        except Exception as e:
            return f"Sorry, I encountered an error processing your request: {str(e)}", []

    def _format_tool_results_response(self, tool_results: List[Dict[str, Any]]) -> str:
        """
        Format tool results into a user-friendly response as a fallback.
        """
        if not tool_results:
            return "Operation completed successfully."

        formatted_parts = []
        for result in tool_results:
            if "outputs" in result and result["outputs"]:
                output = result["outputs"][0]
                if "error" in output:
                    formatted_parts.append(f"Error: {output['error']}")
                else:
                    # Format different types of successful results
                    if "tasks" in output:  # list_tasks result
                        tasks = output["tasks"]
                        if not tasks:
                            formatted_parts.append("You have no tasks.")
                        else:
                            task_list = "\n".join([f"- [{task['id']}] {'[COMPLETED]' if task['completed'] else '[PENDING]'} {task['title']}" for task in tasks])
                            formatted_parts.append(f"Here are your tasks:\n{task_list}")
                    elif "status" in output:  # add_task, complete_task, delete_task, update_task results
                        status = output["status"]
                        title = output.get("title", "Task")
                        formatted_parts.append(f"{title} - {status.capitalize()}.")

        return " ".join(formatted_parts) if formatted_parts else "Operation completed."