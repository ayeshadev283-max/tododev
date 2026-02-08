import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlmodel import SQLModel
from app.models import User, Task  # Import your models

# Load environment from project root
env_path = os.path.join(os.path.dirname(os.getcwd()), '.env')
load_dotenv(env_path)

# Explicitly read the NeonDB connection string from the .env file
with open(env_path, 'r') as f:
    for line in f:
        if line.startswith('DATABASE_URL='):
            database_url = line.split('=', 1)[1].strip()
            break

print(f"Attempting to connect to: {database_url}")

if "neon.tech" in database_url:
    print("Using NeonDB - attempting to create tables...")
    
    # Create engine
    engine = create_engine(database_url)
    
    try:
        # Connect and create tables
        with engine.connect() as conn:
            # Test basic connection
            result = conn.execute(text("SELECT 1")).fetchone()
            print(f"Connection successful: {result}")
            
            # Create tables using SQLModel's metadata
            SQLModel.metadata.create_all(engine)
            print("Tables created successfully in NeonDB!")
            
    except Exception as e:
        print(f"Error connecting to NeonDB: {e}")
else:
    print("Not using NeonDB connection string")