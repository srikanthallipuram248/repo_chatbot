"""
Application Configuration

This module centralizes all application settings using Pydantic Settings.

Features:
- Environment variable loading
- Strong typing
- Validation
- Cached singleton instance
- Logical grouping of settings
"""

from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


# ==========================================================
# Base Settings
# ==========================================================

class BaseConfig(BaseSettings):
    """Base configuration shared across all settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )


# ==========================================================
# Application Settings
# ==========================================================

class AppSettings(BaseConfig):
    """General application settings."""

    APP_NAME: str = "Enterprise AI Knowledge Assistant"

    APP_VERSION: str = "1.0.0"

    APP_ENV: str = "development"

    DEBUG: bool = True

    API_PREFIX: str = "/api/v1"

    API_TITLE: str = "Enterprise AI Knowledge Assistant API"

    API_DESCRIPTION: str = (
        "Enterprise-grade AI Knowledge Platform powered by FastAPI."
    )


# ==========================================================
# Database Settings
# ==========================================================

class DatabaseSettings(BaseConfig):
    """PostgreSQL database configuration."""

    POSTGRES_HOST: str

    POSTGRES_PORT: int = 5432

    POSTGRES_DB: str

    POSTGRES_USER: str

    POSTGRES_PASSWORD: str

    DB_ECHO: bool = False

    DB_POOL_SIZE: int = 20

    DB_MAX_OVERFLOW: int = 30

    DB_POOL_TIMEOUT: int = 30

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        password = quote_plus(self.POSTGRES_PASSWORD)

        return (
            f"postgresql+psycopg://"
            f"{self.POSTGRES_USER}:"
            f"{password}@"
            f"{self.POSTGRES_HOST}:"
            f"{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )


# ==========================================================
# Authentication Settings
# ==========================================================

class AuthSettings(BaseConfig):
    """JWT Authentication configuration."""

    JWT_SECRET_KEY: str

    JWT_ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    PASSWORD_MIN_LENGTH: int = 8


# ==========================================================
# AI Settings
# ==========================================================
class AISettings(BaseConfig):
    """AI Provider configuration."""

    DEFAULT_PROVIDER: str = "groq"

    # ------------------------------------------------------
    # Groq
    # ------------------------------------------------------

    GROQ_API_KEY: str = ""

    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    GROQ_VISION_MODEL: str = "qwen/qwen3.6-27b"

    # ------------------------------------------------------
    # OpenAI
    # ------------------------------------------------------

    OPENAI_API_KEY: str = ""

    OPENAI_MODEL: str = "gpt-5.5"

    # ------------------------------------------------------
    # Gemini
    # ------------------------------------------------------

    GEMINI_API_KEY: str = ""

    GEMINI_MODEL: str = "gemini-2.5-pro"

    # ------------------------------------------------------
    # Ollama
    # ------------------------------------------------------

    OLLAMA_BASE_URL: str = "http://localhost:11434"

    OLLAMA_MODEL: str = "llama3.1"

    # ------------------------------------------------------
    # LLM Generation
    # ------------------------------------------------------

    TEMPERATURE: float = 0.2

    MAX_TOKENS: int = 4096

    LLM_TIMEOUT_SECONDS: int = 120

    LLM_MAX_RETRIES: int = 2
    
    CHUNK_SIZE: int = 1000
    
    CHUNK_OVERLAP: int = 200

    # ======================================================
    # Tavily Web Search
    # ======================================================

    TAVILY_API_KEY: str = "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"

    TAVILY_SEARCH_DEPTH: str = "basic"

    TAVILY_MAX_RESULTS: int = 5

    TAVILY_INCLUDE_ANSWER: bool = True

    TAVILY_INCLUDE_RAW_CONTENT: bool = False

    TAVILY_INCLUDE_IMAGES: bool = False

    # ======================================================
    # LLM Generation
    # ======================================================

    TEMPERATURE: float = 0.2

    MAX_TOKENS: int = 4096

    LLM_TIMEOUT_SECONDS: int = 120

    LLM_MAX_RETRIES: int = 2

    # MODEL: str = GROQ_MODEL


    # ======================================================
    # Hybrid Search
    # ======================================================

    VECTOR_WEIGHT: float = 0.60

    BM25_WEIGHT: float = 0.40

    MIN_HYBRID_SCORE: float = 0.10

    MIN_DOCUMENT_RELEVANCE: float = 0.0

    # Number of candidates retrieved before reranking
    RETRIEVAL_MULTIPLIER: int = 5

    # Minimum number of chunks to retrieve
    MIN_RETRIEVAL: int = 25

    MAX_RETRIEVED_CHUNKS: int = 20

    MAX_REPOSITORY_CHUNKS: int = 50

    MAX_DOCUMENT_CHUNKS: int = 25

    MAX_DATABASE_ROWS: int = 100

    MAX_WEB_RESULTS: int = 5

    # ======================================================
    # Context Builder
    # ======================================================

    MAX_HISTORY_MESSAGES: int = 20

    MAX_CONTEXT_CHARACTERS: int = 60000


    # ======================================================
    # Reranker
    # ======================================================

    ENABLE_RERANKER: bool = True

    RERANKER_MODEL: str = "BAAI/bge-reranker-v2-m3"

    RERANKER_TOP_K: int = 8


    # ======================================================
    # Embeddings
    # ======================================================

    # EMBEDDING_BATCH_SIZE: int = 32

    EMBEDDING_DEVICE: str = "cpu"


# ==========================================================
# OCR Settings
# ==========================================================

class OCRSettings(BaseConfig):
    """OCR configuration."""

    OCR_PROVIDER: str = "paddle"

    OCR_LANGUAGE: str = "en"

    OCR_USE_GPU: bool = False

    OCR_MIN_CONFIDENCE: float = 0.50

    OCR_USE_ANGLE_CLASSIFIER: bool = True

    OCR_ENABLE_PREPROCESSING: bool = True

    OCR_MAX_IMAGE_SIZE: int = 4096
    
    OCR_MIN_WIDTH: int = 1200

    OCR_SUPPORTED_IMAGE_TYPES: str = (
        "jpg,jpeg,png,bmp,tif,tiff,webp,gif"
    )

# ==========================================================
# Qdrant Settings
# ==========================================================

class QdrantSettings(BaseConfig):
    """Qdrant vector database configuration."""

    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333

    # QDRANT_URL: str = "http://localhost:6333"
    # QDRANT_API_KEY: str = ""

    QDRANT_STORAGE_PATH: str = "storage/qdrant"

    QDRANT_COLLECTION: str = "documents"

    EMBEDDING_MODEL: str = "BAAI/bge-m3"

    EMBEDDING_DIMENSION: int = 1024

    EMBEDDING_BATCH_SIZE: int = 8

    EMBEDDING_DEVICE: str = "cpu"
    
# ==========================================================
# Upload Settings
# ==========================================================

class UploadSettings(BaseConfig):
    """File upload configuration."""

    UPLOAD_DIRECTORY: str = "storage/uploads"

    MAX_FILE_SIZE_MB: int = 50

    ALLOWED_EXTENSIONS: str = (
        "pdf,docx,pptx,xlsx,csv,txt,md,png,jpg,jpeg"
    )


# ==========================================================
# Logging Settings
# ==========================================================

class LoggingSettings(BaseConfig):
    """Application logging configuration."""

    LOG_LEVEL: str = "INFO"

    LOG_FILE: str = "storage/logs/application.log"

    LOG_FORMAT: str = (
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )


# ==========================================================
# CORS Settings
# ==========================================================

class CorsSettings(BaseConfig):
    """Cross-Origin Resource Sharing settings."""

    ALLOWED_ORIGINS: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:8000",
            "http://localhost:5173",
        ]
    )

    ALLOW_CREDENTIALS: bool = True

    ALLOW_METHODS: list[str] = Field(
        default_factory=lambda: ["*"]
    )

    ALLOW_HEADERS: list[str] = Field(
        default_factory=lambda: ["*"]
    )

# ==========================================================
# Google Drive Settings
# ==========================================================

class GoogleDriveSettings(BaseConfig):
    """Google OAuth & Drive configuration."""

    GOOGLE_CLIENT_ID: str

    GOOGLE_CLIENT_SECRET: str

    GOOGLE_REDIRECT_URI: str

    GOOGLE_AUTH_URI: str = (
        "https://accounts.google.com/o/oauth2/auth"
    )

    GOOGLE_TOKEN_URI: str = (
        "https://oauth2.googleapis.com/token"
    )

    GOOGLE_DRIVE_SCOPES: str = (
        "https://www.googleapis.com/auth/drive.readonly,"
        "https://www.googleapis.com/auth/userinfo.email,"
        "https://www.googleapis.com/auth/userinfo.profile"
    )

    @property
    def scopes(self) -> list[str]:
        return [
            scope.strip()
            for scope in self.GOOGLE_DRIVE_SCOPES.split(",")
            if scope.strip()
        ]


# ==========================================================
# Root Settings
# ==========================================================

class Settings:

    app = AppSettings()

    database = DatabaseSettings()

    auth = AuthSettings()

    ai = AISettings()

    ocr = OCRSettings()

    qdrant = QdrantSettings()

    upload = UploadSettings()

    logging = LoggingSettings()

    cors = CorsSettings()

    google_drive = GoogleDriveSettings()


# ==========================================================
# Cached Settings Instance
# ==========================================================

@lru_cache
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.
    """
    return Settings()


settings = get_settings()