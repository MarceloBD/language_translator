from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI
    openai_api_key: str = ""
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    
    # OCR Configuration
    ocr_quality_threshold: float = 0.4
    max_translation_attempts: int = 2
    translation_confidence_threshold: float = 0.6
    
    # Temporary files
    temp_upload_dir: str = "/tmp/ocr_uploads"
    
    # Supabase
    supabase_url: str = ""
    supabase_key: str = ""  # anon key
    supabase_service_role_key: str = ""  # service role key for backend
    
    # Stripe
    stripe_secret_key: str = ""
    stripe_publishable_key: str = ""
    stripe_webhook_secret: str = ""
    
    # Stripe Product/Price IDs (set these after creating products in Stripe)
    stripe_price_basic_monthly: str = ""  # price_xxx for Basic plan
    stripe_price_pro_monthly: str = ""  # price_xxx for Pro plan
    stripe_price_credits_100: str = ""  # price_xxx for 100 credits pack
    stripe_price_credits_500: str = ""  # price_xxx for 500 credits pack
    
    # Frontend URL for redirects and CORS
    frontend_url: str = "http://localhost:8081"
    production_frontend_url: Optional[str] = None  # Set this in production
    
    # Subscription quotas
    quota_free: int = 5
    quota_basic: int = 100
    quota_pro: int = 500
    
    # Characters per page (for estimation)
    characters_per_page: int = 2000
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Plan configuration
PLANS = {
    "free": {
        "name": "Free",
        "monthly_pages": 5,
        "price_cents": 0,
        "stripe_price_id": None,
    },
    "basic": {
        "name": "Basic",
        "monthly_pages": 100,
        "price_cents": 999,  # $9.99
        "stripe_price_id": None,  # Set from settings
    },
    "pro": {
        "name": "Pro",
        "monthly_pages": 500,
        "price_cents": 1999,  # $19.99
        "stripe_price_id": None,  # Set from settings
    },
}

CREDIT_PACKS = {
    "standard": {
        "name": "Standard Pack",
        "pages": 100,
        "price_cents": 1499,  # $14.99
        "stripe_price_id": None,  # Set from settings
    },
    "pro": {
        "name": "Pro Pack",
        "pages": 500,
        "price_cents": 4999,  # $49.99
        "stripe_price_id": None,  # Set from settings
    },
}
