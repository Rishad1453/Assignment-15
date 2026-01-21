"""
Configuration management for Medical Data Intelligence System

Loads and manages configuration from environment variables.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)


class Config:
    """
    Configuration management class for the Medical Data Intelligence System.
    
    Loads settings from environment variables with sensible defaults.
    """
    
    # Application Settings
    APP_NAME: str = "Medical Data Intelligence System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # Server Settings
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))
    WORKERS: int = int(os.getenv("WORKERS", "1"))
    RELOAD: bool = os.getenv("RELOAD", "True").lower() == "true"
    
    # Database Settings
    DATABASE_PATH: Path = Path(os.getenv("DATABASE_PATH", "./data"))
    HEART_DISEASE_DB: Path = DATABASE_PATH / "heart_disease.db"
    CANCER_DB: Path = DATABASE_PATH / "cancer.db"
    DIABETES_DB: Path = DATABASE_PATH / "diabetes.db"
    
    # API Settings
    API_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list = ["*"]  # In production, specify actual origins
    
    # Web Search Settings
    SEARCH_API_TYPE: str = os.getenv("SEARCH_API_TYPE", "serpapi").lower()
    SERPAPI_KEY: Optional[str] = os.getenv("SERPAPI_KEY")
    TAVILY_API_KEY: Optional[str] = os.getenv("TAVILY_API_KEY")
    BING_SEARCH_KEY: Optional[str] = os.getenv("BING_SEARCH_KEY")
    
    # Logging Settings
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE: Optional[Path] = Path(os.getenv("LOG_FILE")) if os.getenv("LOG_FILE") else None
    
    # Agent Settings
    ENABLE_DATABASE_TOOLS: bool = os.getenv("ENABLE_DATABASE_TOOLS", "True").lower() == "true"
    ENABLE_WEB_SEARCH: bool = os.getenv("ENABLE_WEB_SEARCH", "True").lower() == "true"
    CLASSIFICATION_CONFIDENCE_THRESHOLD: float = float(os.getenv("CLASSIFICATION_CONFIDENCE_THRESHOLD", "0.5"))
    
    # Timeouts
    QUERY_TIMEOUT: int = int(os.getenv("QUERY_TIMEOUT", "30"))
    SEARCH_TIMEOUT: int = int(os.getenv("SEARCH_TIMEOUT", "10"))
    
    @classmethod
    def validate(cls) -> bool:
        """
        Validate configuration settings.
        
        Returns:
            True if configuration is valid, raises exception otherwise
        """
        # Check database directory exists
        if not cls.DATABASE_PATH.exists():
            cls.DATABASE_PATH.mkdir(parents=True, exist_ok=True)
        
        # Check search API configuration
        if cls.ENABLE_WEB_SEARCH:
            api_keys = {
                "serpapi": cls.SERPAPI_KEY,
                "tavily": cls.TAVILY_API_KEY,
                "bing": cls.BING_SEARCH_KEY
            }
            
            if cls.SEARCH_API_TYPE not in api_keys:
                raise ValueError(f"Invalid SEARCH_API_TYPE: {cls.SEARCH_API_TYPE}")
            
            # Log warning if using web search without API key
            if not api_keys[cls.SEARCH_API_TYPE]:
                import logging
                logging.warning(f"Web search enabled but no API key for {cls.SEARCH_API_TYPE}")
        
        return True
    
    @classmethod
    def to_dict(cls) -> dict:
        """
        Convert configuration to dictionary.
        
        Returns:
            Dictionary of configuration settings
        """
        return {
            "app_name": cls.APP_NAME,
            "app_version": cls.APP_VERSION,
            "debug": cls.DEBUG,
            "environment": cls.ENVIRONMENT,
            "host": cls.HOST,
            "port": cls.PORT,
            "database_path": str(cls.DATABASE_PATH),
            "log_level": cls.LOG_LEVEL,
            "search_api_type": cls.SEARCH_API_TYPE,
            "enable_database_tools": cls.ENABLE_DATABASE_TOOLS,
            "enable_web_search": cls.ENABLE_WEB_SEARCH
        }


# Validate configuration on module load
try:
    Config.validate()
except Exception as e:
    import logging
    logging.error(f"Configuration validation failed: {str(e)}")
