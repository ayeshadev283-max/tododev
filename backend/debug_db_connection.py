"""Debug script to check database connection"""

import os
from pathlib import Path

# Load environment variables from .env file in project root
from dotenv import load_dotenv

# Load environment variables from the project root (where .env is located)
env_path = Path(__file__).parent.parent / ".env"
print(f"Loading environment from: {env_path}")
if env_path.exists():
    load_dotenv(env_path)
    print("Environment variables loaded from .env file")
else:
    print("Warning: .env file not found!")

# Check the DATABASE_URL
database_url = os.getenv("DATABASE_URL")
print(f"DATABASE_URL from environment: {database_url}")

# Now try to import and check the database configuration used by the app
from app.database import DATABASE_URL as app_database_url
print(f"DATABASE_URL used by app: {app_database_url}")

# Check if it's using SQLite or PostgreSQL
if database_url and "sqlite" in database_url.lower():
    print("Application is configured to use SQLite database")
elif database_url and ("postgres" in database_url.lower() or "postgresql" in database_url.lower()):
    print("Application is configured to use PostgreSQL database")
else:
    print("Unknown database configuration")