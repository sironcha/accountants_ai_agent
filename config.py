import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL")

# AI Agent Configuration
AGENT_MODEL = os.getenv("AGENT_MODEL", "gpt-4")
AGENT_TEMPERATURE = float(os.getenv("AGENT_TEMPERATURE", "0.3"))
AGENT_MAX_TOKENS = int(os.getenv("AGENT_MAX_TOKENS", "1000"))

# Feature toggles
ENABLE_RAG = os.getenv("ENABLE_RAG", "true").lower() == "true"
ENABLE_CACHE = os.getenv("ENABLE_CACHE", "true").lower() == "true"

# Advanced fine-tuning parameters
AGENT_TOP_P = float(os.getenv("AGENT_TOP_P", "0.9"))
AGENT_FREQUENCY_PENALTY = float(os.getenv("AGENT_FREQUENCY_PENALTY", "0.1"))
AGENT_PRESENCE_PENALTY = float(os.getenv("AGENT_PRESENCE_PENALTY", "0.1"))

# Performance tuning
AGENT_MAX_RETRIES = int(os.getenv("AGENT_MAX_RETRIES", "3"))
AGENT_RETRY_DELAY = int(os.getenv("AGENT_RETRY_DELAY", "1"))
AGENT_REQUEST_TIMEOUT = int(os.getenv("AGENT_REQUEST_TIMEOUT", "30"))

# Context management
AGENT_MAX_CONVERSATION_HISTORY = int(os.getenv("AGENT_MAX_CONVERSATION_HISTORY", "6"))
AGENT_MAX_CONTEXT_LENGTH = int(os.getenv("AGENT_MAX_CONTEXT_LENGTH", "4000"))
AGENT_SIMILARITY_THRESHOLD = float(os.getenv("AGENT_SIMILARITY_THRESHOLD", "0.3"))