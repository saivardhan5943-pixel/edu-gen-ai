"""
EduGenius AI - Configuration & Settings
Comprehensive environment and runtime settings.
"""

import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOADS_DIR = BASE_DIR / "uploads"
GENERATED_VIDEOS_DIR = BASE_DIR / "generated_videos"
GENERATED_NOTES_DIR = BASE_DIR / "generated_notes"
DATABASE_PATH = BASE_DIR / "database" / "edugenius.db"
ASSETS_DIR = BASE_DIR / "assets"

# Ensure runtime directories exist
for directory in [UPLOADS_DIR, GENERATED_VIDEOS_DIR, GENERATED_NOTES_DIR, ASSETS_DIR, BASE_DIR / "database"]:
    directory.mkdir(parents=True, exist_ok=True)

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATABASE_PATH.as_posix()}")

# AI / LLM Configuration
# Supports: gemini, openai, groq, anthropic, or offline_smart mode
AI_PROVIDER = os.getenv("AI_PROVIDER", "auto")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Default Models
DEFAULT_GEMINI_MODEL = os.getenv("DEFAULT_GEMINI_MODEL", "gemini-1.5-flash")
DEFAULT_OPENAI_MODEL = os.getenv("DEFAULT_OPENAI_MODEL", "gpt-4o-mini")
DEFAULT_GROQ_MODEL = os.getenv("DEFAULT_GROQ_MODEL", "llama-3.3-70b-versatile")

# Application Settings
APP_NAME = "EduGenius AI"
APP_TAGLINE = "Intelligent Personalized Learning & AI Video Generation Platform"
APP_VERSION = "2.0.0"

# Video Engine Settings
VIDEO_FPS = 24
VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720
DEFAULT_VOICE_LANG = "en" # 'en', 'hi', 'te'
SUPPORTED_VOICE_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "es": "Spanish",
    "fr": "French"
}

# Code Runner Settings
CODE_EXECUTION_TIMEOUT = int(os.getenv("CODE_EXECUTION_TIMEOUT", "10")) # seconds
MAX_MEMORY_MB = 256

# Supported Programming Languages
SUPPORTED_LANGUAGES = ["Python", "C", "Java"]

# Gamification Constants
POINTS_PER_LESSON = 50
POINTS_PER_QUIZ_PASS = 100
POINTS_PER_CODE_RUN = 20
POINTS_PER_DOUBT_SOLVED = 30
STREAK_BONUS_MULTIPLIER = 1.15
