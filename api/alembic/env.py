from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

from src.core.config import settings
from src.core.database import Base

# ==========================================================
# Import ALL SQLAlchemy models
# ==========================================================

# Users
from src.modules.users.models.user_model import User

# Chat
from src.modules.chat.models.conversation_model import Conversation
from src.modules.chat.models.message_model import Message

# Documents
from src.modules.documents.models.document_model import Document
from src.modules.documents.models.document_chunk_model import DocumentChunk

# Google Drive
from src.modules.integrations.google_drive.models.google_drive_account_model import (
    GoogleDriveAccount,
)
from src.modules.integrations.google_drive.models.google_oauth_state_model import (
    GoogleOAuthState,
)

# AI Mode
from src.modules.ai_mode.models.ai_settings_model import AISettings
from src.modules.ai_mode.models.ai_usage_model import AIUsage

# Repos
from src.modules.repositories.models.repository_file_model import RepositoryFileModel
from src.modules.repositories.models.repository_model import RepositoryModel
from src.modules.repositories.models.repository_analysis_model import (
    RepositoryAnalysisModel,
)

# ==========================================================
# Alembic Config
# ==========================================================

config = context.config

config.set_main_option(
    "sqlalchemy.url",
    settings.database.DATABASE_URL.replace("%", "%%"),
)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


# ==========================================================
# Offline Migration
# ==========================================================

def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


# ==========================================================
# Online Migration
# ==========================================================

def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()