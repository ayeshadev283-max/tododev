#!/usr/bin/env python3
"""
Script to initialize database tables for the new chat system.
"""

from sqlmodel import SQLModel
from src.config.database import engine
from src.models.conversation import Conversation
from src.models.message import Message  # Import all models to register them

def create_tables():
    """Create all database tables."""
    print("Creating database tables...")

    # This will create all tables for models that inherit from SQLModel
    SQLModel.metadata.create_all(engine)

    print("Database tables created successfully!")

if __name__ == "__main__":
    create_tables()