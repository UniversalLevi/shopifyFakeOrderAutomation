"""
Configuration module for Shopify Order Automation.
Handles environment variables and application settings.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration."""
    
    # Shopify API credentials
    SHOPIFY_ACCESS_TOKEN = os.getenv("SHOPIFY_ACCESS_TOKEN", "")
    SHOPIFY_STORE_URL = os.getenv("SHOPIFY_STORE_URL", "").rstrip("/")
    SHOPIFY_API_VERSION = os.getenv("SHOPIFY_API_VERSION", "2024-01")
    
    # Retry settings
    MAX_RETRY_ATTEMPTS = int(os.getenv("MAX_RETRY_ATTEMPTS", "3"))
    RETRY_BACKOFF_FACTOR = float(os.getenv("RETRY_BACKOFF_FACTOR", "2.0"))
    RETRY_INITIAL_DELAY = float(os.getenv("RETRY_INITIAL_DELAY", "1.0"))
    
    # Rate limiting
    REQUESTS_PER_SECOND = float(os.getenv("REQUESTS_PER_SECOND", "2.0"))
    BATCH_SIZE = int(os.getenv("BATCH_SIZE", "10"))
    
    # Logging
    LOG_FILE = os.getenv("LOG_FILE", "order_logs.json")
    LOG_DIR = os.getenv("LOG_DIR", "logs")
    
    # Order settings
    SEND_ORDER_CONFIRMATION_EMAIL = os.getenv("SEND_ORDER_CONFIRMATION_EMAIL", "false").lower() == "true"
    DEFAULT_ORDER_TAGS = os.getenv("DEFAULT_ORDER_TAGS", "auto-created,COD").split(",")
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        errors = []
        
        if not cls.SHOPIFY_ACCESS_TOKEN:
            errors.append("SHOPIFY_ACCESS_TOKEN is required")
        
        if not cls.SHOPIFY_STORE_URL:
            errors.append("SHOPIFY_STORE_URL is required")
        
        if not cls.SHOPIFY_API_VERSION:
            errors.append("SHOPIFY_API_VERSION is required")
        
        if errors:
            raise ValueError("Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))
        
        return True
    
    @classmethod
    def get_api_base_url(cls):
        """Get the base URL for Shopify Admin API."""
        return f"{cls.SHOPIFY_STORE_URL}/admin/api/{cls.SHOPIFY_API_VERSION}"

