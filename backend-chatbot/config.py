from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Google API Key (REQUIRED for Gemini model)
# Get your key at: https://aistudio.google.com/apikey
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("⚠️  WARNING: GOOGLE_API_KEY not found in .env file!")
    print("   Gemini model will not be available.")
    print("   Get your key at: https://aistudio.google.com/apikey")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR = os.getenv("LOG_DIR", "logs")