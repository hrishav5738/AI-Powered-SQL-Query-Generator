"""
Core configuration module for environment variables and application settings.
Centralizes all configuration management with validation.
"""

from dotenv import load_dotenv
load_dotenv()



from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Attributes:
        groq_api_key: API key for Groq LLM service
        app_name: Application name for logging and identification
        debug: Debug mode flag
        api_host: FastAPI server host
        api_port: FastAPI server port
        llm_model: Default LLM model to use
        llm_temperature: Temperature setting for LLM generation
        llm_max_tokens: Maximum tokens for LLM response
    """
    
    # Required settings
    groq_api_key: str
    # gemini_api_key: str

    # Optional application settings with defaults
    app_name: str = "AI-Powered SQL Query Generator"
    debug: bool = False
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # LLM settings
    llm_model: str = "llama3-70b-8192"  # Options: llama3-70b-8192, mixtral-8x7b-32768
    llm_temperature: float = 0.1  # Low temperature for deterministic SQL
    llm_max_tokens: int = 1024
    llm_timeout: int = 30  # seconds
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Factory function to create and cache settings instance.
    Uses LRU cache to ensure singleton pattern.
    
    Returns:
        Settings: Cached settings instance
    
    Raises:
        ValidationError: If required environment variables are missing
    """
    return Settings()