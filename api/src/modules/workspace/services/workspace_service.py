from __future__ import annotations

from typing import Any

from src.core.logging import get_logger

logger = get_logger(__name__)


class WorkspaceService:
    """
    Enterprise Workspace Service.

    Responsibilities
    ----------------
    Provides workspace-level information without using an LLM.

    Examples
    --------
    - How many files are uploaded?
    - List repositories
    - Recent uploads
    - Connected services
    - Workspace summary

    This service orchestrates existing repositories/services.
    """

    def __init__(
        self,
        *,
        document_repository=None,
        repository_repository=None,
        conversation_repository=None,
        google_drive_repository=None,
    ) -> None:

        self.document_repository = document_repository
        self.repository_repository = repository_repository
        self.conversation_repository = conversation_repository
        self.google_drive_repository = google_drive_repository

    # =====================================================
    # Workspace Summary
    # =====================================================

    def get_workspace_summary(
        self,
        user_id: int | None = None,
    ) -> dict[str, Any]:

        return {
            "documents": self.get_document_count(user_id),
            "repositories": self.get_repository_count(user_id),
            "conversations": self.get_conversation_count(user_id),
            "google_accounts": self.get_google_account_count(user_id),
        }

    # =====================================================
    # Documents
    # =====================================================

    def get_document_count(
        self,
        user_id: int | None = None,
    ) -> int:

        if self.document_repository is None:
            return 0

        if hasattr(self.document_repository, "count"):
            return self.document_repository.count(user_id)

        return 0

    def get_recent_documents(
        self,
        user_id: int | None = None,
        limit: int = 10,
    ) -> list[dict]:

        if self.document_repository is None:
            return []

        if hasattr(self.document_repository, "get_recent"):
            return self.document_repository.get_recent(
                user_id=user_id,
                limit=limit,
            )

        return []

    # =====================================================
    # Repository
    # =====================================================

    def get_repository_count(
        self,
        user_id: int | None = None,
    ) -> int:

        if self.repository_repository is None:
            return 0

        if hasattr(self.repository_repository, "count"):
            return self.repository_repository.count(user_id)

        return 0

    def get_repositories(
        self,
        user_id: int | None = None,
    ) -> list[dict]:

        if self.repository_repository is None:
            return []

        if hasattr(self.repository_repository, "list"):
            return self.repository_repository.list(user_id)

        return []

    # =====================================================
    # Conversation
    # =====================================================

    def get_conversation_count(
        self,
        user_id: int | None = None,
    ) -> int:

        if self.conversation_repository is None:
            return 0

        if hasattr(self.conversation_repository, "count"):
            return self.conversation_repository.count(user_id)

        return 0

    # =====================================================
    # Google Drive
    # =====================================================

    def get_google_account_count(
        self,
        user_id: int | None = None,
    ) -> int:

        if self.google_drive_repository is None:
            return 0

        if hasattr(self.google_drive_repository, "count"):
            return self.google_drive_repository.count(user_id)

        return 0

    # =====================================================
    # Generic
    # =====================================================

    def execute(
        self,
        *,
        question: str,
        user_id: int | None = None,
    ) -> dict[str, Any]:
        """
        Execute a workspace request.

        This service answers workspace metadata
        questions without using an LLM.
        """

        question = question.lower()

        # ==========================================
        # Document count
        # ==========================================

        if any(
            word in question
            for word in (
                "count",
                "how many",
                "number of",
                "total",
            )
        ) and any(
            word in question
            for word in (
                "file",
                "files",
                "document",
                "documents",
                "pdf",
                "doc",
            )
        ):

            return {
                "type": "document_count",
                "answer": f"You have {self.get_document_count(user_id)} uploaded documents.",
                "data": self.get_document_count(user_id),
            }

        # ==========================================
        # Recent documents
        # ==========================================

        if any(
            word in question
            for word in (
                "recent",
                "latest",
                "last",
            )
        ):

            docs = self.get_recent_documents(user_id)

            return {
                "type": "recent_documents",
                "answer": "Recent uploaded documents retrieved.",
                "data": docs,
            }

        # ==========================================
        # Repository
        # ==========================================

        if any(
            word in question
            for word in (
                "repository",
                "repositories",
                "repo",
                "repos",
            )
        ):

            repos = self.get_repositories(user_id)

            return {
                "type": "repositories",
                "answer": f"Found {len(repos)} repositories.",
                "data": repos,
            }

        # ==========================================
        # Workspace summary
        # ==========================================

        if "workspace" in question:

            summary = self.get_workspace_summary(user_id)

            return {
                "type": "workspace",
                "answer": "Workspace summary generated.",
                "data": summary,
            }

        # ==========================================
        # Default
        # ==========================================

        summary = self.get_workspace_summary(user_id)

        return {
            "type": "workspace",
            "answer": "Workspace summary generated.",
            "data": summary,
        }