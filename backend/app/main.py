"""Main FastAPI application entry point."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from .env file in project root
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import auth, health, tasks

# Try to import the new chat functionality if it exists
try:
    from src.api.chat import router as chat_router
    CHAT_AVAILABLE = True
except ImportError:
    print("New chat system not available")
    CHAT_AVAILABLE = False

# Try to import the new conversations functionality if it exists
try:
    from src.api.conversations import router as conversations_router
    CONVERSATIONS_AVAILABLE = True
except ImportError:
    print("Conversations system not available")
    CONVERSATIONS_AVAILABLE = False

# Environment variable validation at startup
BETTER_AUTH_SECRET = os.getenv("BETTER_AUTH_SECRET")
if not BETTER_AUTH_SECRET or BETTER_AUTH_SECRET == "your-secret-key-min-32-chars-here":
    print("WARNING: BETTER_AUTH_SECRET not set or using default value!")
    print("   Set BETTER_AUTH_SECRET environment variable for production.")
    print("   This secret must match the frontend BETTER_AUTH_SECRET.")

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("WARNING: DATABASE_URL not set!")
    print("   Set DATABASE_URL to connect to PostgreSQL.")

app = FastAPI(
    title="Todo API",
    description="Multi-user todo application API with JWT authentication",
    version="2.0.0",
)

# CORS configuration
# Use wildcard to allow all origins temporarily for testing
print("CORS configured to allow all origins")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(health.router)
if CHAT_AVAILABLE:
    app.include_router(chat_router)
if CONVERSATIONS_AVAILABLE:
    app.include_router(conversations_router)


@app.get("/")
def read_root():
    """Root endpoint - API health check."""
    return {"message": "Todo API v2.0", "status": "healthy"}
