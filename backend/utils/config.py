from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration"""
    
    # API Keys
    google_api_key: str
    
    # Environment
    environment: str = "development"
    log_level: str = "INFO"
    
    # RAG Parameters
    similarity_threshold: float = 0.70
    max_tokens: int = 150
    chunk_size: int = 400
    chunk_overlap: int = 75
    top_k_results: int = 3
    
    # Model Configuration
    embedding_model: str = "models/gemini-embedding-001"
    llm_model: str = "models/gemini-2.5-flash"
    
    class Config:
        env_file = "backend/.env"
        case_sensitive = False


settings = Settings()
