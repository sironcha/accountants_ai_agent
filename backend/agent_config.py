# Agent Fine-Tuning Configuration
# This file contains all configurable parameters for fine-tuning the AI agent

import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class AgentConfig:
    """Centralized configuration for agent fine-tuning parameters and environment variables"""
    
    # ============================================================================
    # ENVIRONMENT VARIABLES (Sensitive Data)
    # ============================================================================
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    DATABASE_URL = os.getenv("DATABASE_URL")
    
    # PostgreSQL Configuration
    POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "accountant_ai")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
    
    # PgAdmin Configuration
    PGADMIN_DEFAULT_EMAIL = os.getenv("PGADMIN_DEFAULT_EMAIL", "admin@admin.com")
    PGADMIN_DEFAULT_PASSWORD = os.getenv("PGADMIN_DEFAULT_PASSWORD", "admin")
    
    # ============================================================================
    # AI AGENT CONFIGURATION (with defaults)
    # ============================================================================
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
    
    # ============================================================================
    # ADVANCED CONFIGURATION (Business Logic)
    # ============================================================================
    
    # OpenAI Model Configuration
    DEFAULT_MODEL = "gpt-4"
    FALLBACK_MODEL = "gpt-3.5-turbo"
    
    # Response Generation Parameters
    DEFAULT_TEMPERATURE = 0.3  # Controls creativity (0.0 = deterministic, 1.0 = very creative)
    DEFAULT_MAX_TOKENS = 1000  # Maximum response length
    DEFAULT_TOP_P = 0.9  # Nucleus sampling parameter
    DEFAULT_FREQUENCY_PENALTY = 0.1  # Reduces repetition
    DEFAULT_PRESENCE_PENALTY = 0.1  # Encourages new topics
    
    # Context Management
    MAX_CONVERSATION_HISTORY = 6  # Number of previous messages to include
    MAX_CONTEXT_LENGTH = 4000  # Maximum context tokens
    SIMILARITY_THRESHOLD = 0.3  # RAG similarity threshold
    
    # RAG Configuration
    RAG_TOP_K = 3  # Number of relevant documents to retrieve
    RAG_CHUNK_SIZE = 1000  # Document chunk size for processing
    RAG_OVERLAP = 200  # Overlap between chunks
    
    # Cache Configuration
    CACHE_ENABLED = True
    CACHE_TTL = 3600  # Cache time-to-live in seconds
    CACHE_SIMILARITY_THRESHOLD = 0.8  # Minimum similarity for cache hits
    
    # Conversation Memory
    SESSION_TIMEOUT = 3600  # Session timeout in seconds
    MAX_SESSION_MESSAGES = 50  # Maximum messages per session
    
    # Response Quality
    MIN_RESPONSE_LENGTH = 50  # Minimum response length
    MAX_RESPONSE_LENGTH = 2000  # Maximum response length
    
    # Error Handling
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
    EXPONENTIAL_BACKOFF = True
    
    # Performance Tuning
    ENABLE_STREAMING = False
    REQUEST_TIMEOUT = 30  # seconds
    
    # Specialized Response Types
    RESPONSE_TYPES = {
        "accounting_advice": {
            "temperature": 0.2,
            "max_tokens": 1200,
            "system_message": "You are an expert accountant providing professional advice."
        },
        "tax_planning": {
            "temperature": 0.1,
            "max_tokens": 1500,
            "system_message": "You are a tax planning specialist with deep knowledge of current tax laws."
        },
        "general_consultation": {
            "temperature": 0.4,
            "max_tokens": 800,
            "system_message": "You are a helpful financial consultant."
        }
    }
    
    # ============================================================================
    # CONVENIENCE METHODS
    # ============================================================================
    
    @classmethod
    def get_openai_api_key(cls) -> str:
        """Get OpenAI API key with validation"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        return cls.OPENAI_API_KEY
    
    @classmethod
    def get_database_url(cls) -> str:
        """Get database URL with validation"""
        if not cls.DATABASE_URL:
            raise ValueError("DATABASE_URL environment variable is required")
        return cls.DATABASE_URL
    
    @classmethod
    def get_model_config(cls, response_type: str = "general") -> Dict[str, Any]:
        """Get configuration for specific response type"""
        if response_type in cls.RESPONSE_TYPES:
            return cls.RESPONSE_TYPES[response_type]
        return {
            "temperature": cls.DEFAULT_TEMPERATURE,
            "max_tokens": cls.DEFAULT_MAX_TOKENS,
            "system_message": "You are an AI-powered Accountant and Tax Advisor."
        }
    
    @classmethod
    def get_environment_config(cls) -> Dict[str, Any]:
        """Get configuration from environment variables"""
        return {
            "model": cls.AGENT_MODEL,
            "temperature": cls.AGENT_TEMPERATURE,
            "max_tokens": cls.AGENT_MAX_TOKENS,
            "enable_rag": cls.ENABLE_RAG,
            "enable_cache": cls.ENABLE_CACHE,
            "openai_api_key": cls.OPENAI_API_KEY,
            "database_url": cls.DATABASE_URL,
        }
    
    @classmethod
    def validate_configuration(cls) -> Dict[str, Any]:
        """Validate that all required configuration is present"""
        validation_result = {
            "valid": True,
            "missing": [],
            "warnings": []
        }
        
        # Check required environment variables
        if not cls.OPENAI_API_KEY:
            validation_result["valid"] = False
            validation_result["missing"].append("OPENAI_API_KEY")
        
        if not cls.DATABASE_URL:
            validation_result["valid"] = False
            validation_result["missing"].append("DATABASE_URL")
        
        # Check for default values (warnings)
        if cls.AGENT_MODEL == "gpt-4" and not cls.OPENAI_API_KEY:
            validation_result["warnings"].append("Using default model without API key")
        
        return validation_result 