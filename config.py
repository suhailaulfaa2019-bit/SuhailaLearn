"""
SuhailaLearn - Configuration File
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"

# Gemini API Endpoint
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

# Data Storage
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
CHAT_HISTORY_FILE = os.path.join(DATA_DIR, "chat_history.json")
STUDY_PLANS_FILE = os.path.join(DATA_DIR, "study_plans.json")
QUIZ_RESULTS_FILE = os.path.join(DATA_DIR, "quiz_results.json")
DOCUMENTS_FILE = os.path.join(DATA_DIR, "documents.json")

# Upload Settings
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx'}

# App Settings
DEBUG = True
PORT = 5000
