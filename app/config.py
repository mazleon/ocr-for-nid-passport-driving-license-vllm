"""Configuration management for OCR API."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Configuration
    app_name: str = "NID OCR API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    debug: bool = False
    
    # Model Configuration
    model_path: str = "nanonets/Nanonets-OCR-s"
    max_new_tokens: int = 15000
    device_map: str = "auto"
    dtype: str = "auto"
    
    # File Upload Configuration
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_extensions: set = {".jpg", ".jpeg", ".png"}
    upload_dir: str = "temp_uploads"
    
    # Performance Configuration
    enable_caching: bool = True
    cache_ttl: int = 3600  # 1 hour
    
    # Security
    cors_origins: list = ["*"]
    api_key_enabled: bool = False
    api_key: str = ""
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"
    log_dir: str = "logs"
    log_file: str = "ocr_api.log"
    log_max_bytes: int = 10 * 1024 * 1024  # 10MB
    log_backup_count: int = 5
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
