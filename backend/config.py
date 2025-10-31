"""
Configuration constants for the application
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = "gpt-4o-mini"
OPENAI_TEMPERATURE_ANALYSIS = 0.3
OPENAI_TEMPERATURE_CHAT = 0.7

# File Upload Configuration
MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = [".docx"]

# CORS Configuration
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
ALLOWED_ORIGINS = [FRONTEND_URL, "http://localhost:5173", "https://*.vercel.app"]

# Directory Configuration
UPLOAD_DIR = "uploads"

# API Configuration
API_TITLE = "Legal Document Filler API"
API_VERSION = "1.0.0"

