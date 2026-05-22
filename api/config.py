"""
Configuration management for DOCKEY'S API
Supports multiple environments and secure credential handling
"""

from typing import Optional, List
from pydantic import Field, validator
from pydantic_settings import BaseSettings
from pathlib import Path
import secrets


class Config(BaseSettings):
    """Production-grade configuration with validation"""
    
    # Application Settings
    APP_NAME: str = "DOCKEY'S"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = Field(default="production", pattern="^(development|staging|production)$")
    
    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4
    RELOAD: bool = False
    
    # Security Settings
    SECRET_KEY: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    JWT_SECRET_KEY: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_MIN_LENGTH: int = 8
    
    # CORS Settings
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]
    
    # Database Settings (Local Storage Fallback)
    DATABASE_URL: str = "sqlite:///./dockey_local.db"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # AI Model Settings
    MODEL_NAME: str = "llama-3.3-70b-versatile"
    MODEL_PROVIDER: str = Field(default="groq", pattern="^(groq|openai|local)$")
    API_KEY: str = ""
    TOKEN_SIZE: int = 512
    TEMPERATURE: float = 0.7
    MAX_RETRIES: int = 3
    
    # Local Model Settings
    LOCAL_MODEL_PATH: Optional[Path] = None
    LOCAL_MODEL_TYPE: str = Field(default="gguf", pattern="^(gguf|pytorch|onnx)$")
    USE_GPU: bool = True
    
    # Embedding Settings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    
    # Vector Store Settings
    VECTOR_STORE_TYPE: str = Field(default="chroma", pattern="^(chroma|faiss|pinecone)$")
    VECTOR_STORE_PATH: str = "./chroma_db"
    COLLECTION_NAME: str = "dockey_documents"
    
    # Supabase Settings (Optional Cloud Storage)
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None
    SUPABASE_SERVICE_ROLE: Optional[str] = None
    SUPABASE_BUCKET: str = "Beaker"
    
    # File Upload Settings
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".csv", ".json", ".md", ".txt", ".docx"]
    UPLOAD_DIR: Path = Path("./uploads")
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    
    # Logging Settings
    LOG_LEVEL: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    LOG_FILE: Optional[Path] = Path("./logs/dockey.log")
    LOG_ROTATION: str = "1 day"
    LOG_RETENTION: str = "30 days"
    
    # Cache Settings
    CACHE_ENABLED: bool = True
    CACHE_TTL: int = 3600  # 1 hour
    REDIS_URL: Optional[str] = None
    
    # Testing Settings
    TESTING: bool = False
    TEST_DATABASE_URL: str = "sqlite:///./test_dockey.db"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"
    
    @validator("UPLOAD_DIR", "LOG_FILE", pre=True, always=True)
    def create_directories(cls, v):
        """Ensure directories exist"""
        if v:
            path = Path(v)
            if path.suffix:  # It's a file
                path.parent.mkdir(parents=True, exist_ok=True)
            else:  # It's a directory
                path.mkdir(parents=True, exist_ok=True)
        return v
    
    @validator("LOCAL_MODEL_PATH", pre=True)
    def validate_model_path(cls, v):
        """Validate local model path exists if provided"""
        if v and not Path(v).exists():
            raise ValueError(f"Local model path does not exist: {v}")
        return v
    
    def is_cloud_storage_enabled(self) -> bool:
        """Check if cloud storage is configured"""
        return bool(self.SUPABASE_URL and self.SUPABASE_KEY)
    
    def is_local_model_enabled(self) -> bool:
        """Check if local model is configured"""
        return bool(self.LOCAL_MODEL_PATH and self.LOCAL_MODEL_PATH.exists())
    
    def get_database_url(self) -> str:
        """Get appropriate database URL based on environment"""
        if self.TESTING:
            return self.TEST_DATABASE_URL
        return self.DATABASE_URL


# Global configuration instance
config = Config()

# Made with Bob
