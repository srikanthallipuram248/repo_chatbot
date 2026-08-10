from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.core.logging import get_logger
from src.ai.vectorstores.qdrant_service import QdrantService
# ==========================================================
# Authentication & Users
# ==========================================================

from src.modules.authentication.api.auth_router import (
    router as auth_router,
)
from src.modules.users.api.users_router import (
    router as users_router,
)

# ==========================================================
# Google Drive
# ==========================================================

from src.modules.integrations.google_drive.api.google_drive_router import (
    router as google_drive_router,
)

# ==========================================================
# Documents
# ==========================================================

from src.modules.documents.api.document_router import (
    router as document_router,
)

# ==========================================================
# Chat
# ==========================================================

from src.modules.chat.api.chat_router import (
    router as chat_router,
)
from src.modules.chat.api.conversation_router import (
    router as conversation_router,
)
from src.modules.chat.api.message_router import (
    router as message_router,
)

# ==========================================================
# AI Mode
# ==========================================================

from src.modules.ai_mode.api.ai_mode_router import (
    router as ai_mode_router,
)

# ==========================================================
# Import models so SQLAlchemy registers them
# ==========================================================

# Users
from src.modules.users.models.user_model import User

# Documents
from src.modules.documents.models.document_model import (
    Document,
)
from src.modules.documents.models.document_chunk_model import (
    DocumentChunk,
)

# Chat
from src.modules.chat.models.conversation_model import (
    Conversation,
)
from src.modules.chat.models.message_model import (
    Message,
)

# AI Mode
from src.modules.ai_mode.models.ai_settings_model import (
    AISettings,
)
from src.modules.ai_mode.models.ai_usage_model import (
    AIUsage,
)

# Repositories
from src.modules.repositories.models.repository_model import (
    RepositoryModel,
)
from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)


# ==========================================================
# Database
# ==========================================================
from src.modules.databases.api.database_router import (
    router as database_router,
)

# ==========================================================
# Repositories
# ==========================================================

from src.modules.repositories.api.repository_router import (
    router as repository_router,
)
# ==========================================================
# Repository Dashboard
# ==========================================================

from src.modules.repositories.api.repository_dashboard_router import (
    router as repository_dashboard_router,
)

# ===========================
# Repistory symbol router
# =========================
from src.modules.repositories.api.repository_symbol_router import (
    router as repository_symbol_router,
)

from src.modules.repositories.api.repository_tree_router import (
    router as repository_tree_router,
)

from src.modules.repositories.api.repository_search_router import (
    router as repository_search_router,
)

from src.modules.repositories.api.repository_dependency_router import (
    router as repository_dependency_router,
)


from src.modules.repositories.models.repository_model import (
    RepositoryModel,
)

from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)

from src.modules.repositories.models.repository_analysis_model import (
    RepositoryAnalysisModel,
)






logger = get_logger(__name__)

API_PREFIX = settings.app.API_PREFIX


# ==========================================================
# Application Lifespan
# ==========================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("=" * 60)
    logger.info("Starting %s", settings.app.APP_NAME)
    logger.info("Version          : %s", settings.app.APP_VERSION)
    logger.info("API Prefix       : %s", API_PREFIX)

    logger.info(
        "Embedding Model  : %s",
        settings.qdrant.EMBEDDING_MODEL,
    )

    logger.info(
        "Qdrant Collection: %s",
        settings.qdrant.QDRANT_COLLECTION,
    )

    # ======================================================
    # Initialize Qdrant ONCE during application startup
    # ======================================================

    logger.info("Initializing Qdrant...")

    qdrant_service = QdrantService()

    logger.info(
        "Qdrant initialized successfully | healthy=%s",
        qdrant_service.health_check(),
    )

    logger.info("AI Engine        : Ready")
    logger.info("=" * 60)

    yield

    logger.info("=" * 60)
    logger.info("Shutting down %s", settings.app.APP_NAME)
    logger.info("=" * 60)


# ==========================================================
# FastAPI Application
# ==========================================================

app = FastAPI(
    title=settings.app.APP_NAME,
    description="Enterprise AI Knowledge Platform",
    version=settings.app.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"{API_PREFIX}/openapi.json",
)

# ==========================================================
# Middleware
# ==========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================================
# API Routers
# ==========================================================

def register_routers(app: FastAPI) -> None:
    """
    Register all API routers.
    """

    app.include_router(
        auth_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        users_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        google_drive_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        document_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        chat_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        conversation_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        message_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        ai_mode_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        repository_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        repository_dashboard_router,
        prefix=API_PREFIX,
    )
    app.include_router(
        database_router,
        prefix=API_PREFIX
    )

    app.include_router(
        repository_symbol_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        repository_tree_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        repository_search_router,
        prefix=API_PREFIX,
    )

    app.include_router(
        repository_dependency_router,
        prefix=API_PREFIX,
    )



register_routers(app)

# ==========================================================
# System Endpoints
# ==========================================================

@app.get("/", tags=["System"])
async def root():
    return {
        "application": settings.app.APP_NAME,
        "version": settings.app.APP_VERSION,
        "status": "running",
    }


@app.get("/health", tags=["System"])
async def health():
    return {
        "status": "healthy",
        "application": settings.app.APP_NAME,
        "version": settings.app.APP_VERSION,
        "environment": settings.app.ENVIRONMENT,
    }


@app.get("/ready", tags=["System"])
async def ready():
    return {
        "status": "ready",
        "application": settings.app.APP_NAME,
        "version": settings.app.APP_VERSION,
    }


@app.get("/info", tags=["System"])
async def info():
    return {
        "application": settings.app.APP_NAME,
        "version": settings.app.APP_VERSION,
        "environment": settings.app.ENVIRONMENT,
        "api_prefix": API_PREFIX,
    }