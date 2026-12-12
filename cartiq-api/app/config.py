import os
from pathlib import Path
from dotenv import load_dotenv
from secrets import token_hex

# Load environment variables from .env file
load_dotenv()

# Ollama Cloud — Claude Agent SDK backend
OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "https://ollama.com/api")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen-3.5:27b")

# Claude Agent SDK
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
AGENT_SKILLS_DIR = os.getenv(
    "AGENT_SKILLS_DIR",
    os.path.join(os.path.dirname(__file__), "skills"),
)
AGENT_SESSIONS_DIR = os.getenv(
    "AGENT_SESSIONS_DIR",
    os.path.join(os.path.dirname(__file__), "..", ".sessions"),
)

# Email settings
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL", "noreply@example.com")
SMTP_TLS = os.getenv("SMTP_TLS", "True").lower() == "true"

# Application settings
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

# Generate a secure secret key if not provided
SECRET_KEY = os.getenv("SECRET_KEY", token_hex(32))

# NNG Discovery and Pub/Sub settings
NNG_DISCOVERY_ADDRESS = os.getenv("NNG_DISCOVERY_ADDRESS", "tcp://127.0.0.1:5560")
NNG_PUBSUB_BASE_PORT = int(os.getenv("NNG_PUBSUB_BASE_PORT", "5570"))
CHANNEL_LOGS = os.getenv("CHANNEL_LOGS", "logs/nng_pubsub")

static_path = os.path.join(os.path.dirname(__file__), "static")