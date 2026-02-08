import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file in project root FIRST
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# Now import and run the app
from app.main import app
import uvicorn

if __name__ == "__main__":
    # Use port 7860 for Hugging Face Spaces, fallback to 8001 for local development
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)