from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path

# Load the .env file from multiple possible locations
possible_paths = [
    Path.cwd() / ".env",                    # Current working directory (for Docker)
    Path(__file__).parent.parent.parent / ".env",  # backend/ directory
    Path(__file__).parent.parent.parent.parent / ".env",  # Project root
    Path.home() / ".env",                   # Home directory
]

env_path = None
for path in possible_paths:
    if path and path.exists():
        env_path = path
        break

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """
    # Database settings
    database_url: str
    db_echo: bool = False  # Set to True to log SQL queries

    # AI Provider settings
    cohere_api_key: str = ""
    cohere_generation_model: str = "command-r-plus-08-2024"  # Model to use for generation

    # OpenAI settings
    openai_api_key: str = ""
    openai_assistant_id: str = ""

    # Application settings
    app_name: str = "Todo AI Chatbot API"
    api_v1_prefix: str = "/api/v1"
    debug: bool = False
    secret_key: str = "your-secret-key-here"

    # Better Auth settings
    auth_secret: str = "your-auth-secret-here"
    auth_url: str = "http://localhost:3000"

    # MCP Server settings
    mcp_server_url: str = "http://localhost:8001"

    class Config:
        env_file = str(env_path) if env_path else ".env"
        extra = "ignore"  # Ignore extra fields in .env that aren't defined in the model


# Create a global settings instance
settings = Settings()