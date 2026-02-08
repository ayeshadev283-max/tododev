import os
import sys
from dotenv import load_dotenv

# Load the environment variables from the .env file in the parent directory
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

# Override the DATABASE_URL to use NeonDB
os.environ['DATABASE_URL'] = 'postgresql://neondb_owner:npg_Ekz6CeDyL4qA@ep-silent-voice-ahbrag7u-pooler.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require'

print("Starting server with NeonDB configuration...")

# Now import and run uvicorn
import uvicorn
from app.main import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)