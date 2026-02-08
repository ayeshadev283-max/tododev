import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file in project root FIRST
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

print('DATABASE_URL from environment:', os.getenv('DATABASE_URL'))
print('BETTER_AUTH_SECRET from environment:', os.getenv('BETTER_AUTH_SECRET'))

# Test importing the modules to see if there are any import errors
try:
    from app.database import engine
    print("Database engine created successfully")
    
    from app.models import User, Task
    print("Models imported successfully")
    
    from app.main import app
    print("App imported successfully")
    
    # Try to create tables
    from sqlmodel import SQLModel
    SQLModel.metadata.create_all(engine)
    print("Tables created successfully")
    
except Exception as e:
    print(f"Error during setup: {e}")
    import traceback
    traceback.print_exc()

# Now try to run the server
try:
    import uvicorn
    print("About to run uvicorn...")
    uvicorn.run(app, host='127.0.0.1', port=8001, log_level='info')
except Exception as e:
    print(f"Error running uvicorn: {e}")
    import traceback
    traceback.print_exc()