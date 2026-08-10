from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from src.core.logging import get_logger

from src.ai.providers.provider_factory import (
    ProviderFactory
)
from src.ai.prompts.repository_prompt import (
    RepositoryPrompt,
)

from src.modules.repositories.services.repository_file_service import (
    RepositoryFileService,
)

from src.modules.repositories.services.repository_search_service import (
    RepositorySearchService,
)

logger = get_logger(__name__)


class RepositoryAIService:
    """
    Repository AI Service.

    Responsibilities
    ----------------
    - Explain file
    - Explain class
    - Explain function
    - Generate documentation
    - Generate unit tests
    - Review code
    - Refactor code

    Uses existing repository services.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

        self.provider = ProviderFactory.get_provider()

        self.file_service = RepositoryFileService(db)

        self.search_service = RepositorySearchService(
            db,
        )

    # ==========================================================
    # Explain File
    # ==========================================================

    async def explain_file(
        self,
        *,
        repository_id: UUID,
        file_path: str,
    ) -> str:

        logger.info(
            "Explaining repository file | repository=%s file=%s",
            repository_id,
            file_path,
        )

        file = self._get_file(
            repository_id=repository_id,
            file_path=file_path,
        )

        prompt = RepositoryPrompt.explain_file(
            file_path=file.path,
            content=file.content,
        )

        response = await self.provider.generate(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        )

        return response["answer"]


    # ==========================================================
    # Explain Function
    # ==========================================================

    async def explain_function(
        self,
        *,
        repository_id: UUID,
        file_path: str,
        function_name: str,
    ) -> str:
        """
        Explain a function inside a repository.
        """

        file = self._get_file(
            repository_id=repository_id,
            file_path=file_path,
        )

        prompt = RepositoryPrompt.explain_function(
            file_path=file.path,
            function_name=function_name,
            content=file.content,
        )

        response = await self.provider.generate(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        )

        return response["answer"]

    # ==========================================================
    # Explain Class
    # ==========================================================

    async def explain_class(
        self,
        *,
        repository_id: UUID,
        file_path: str,
        class_name: str,
    ) -> str:
        """
        Explain a class inside a repository.
        """

        file = self._get_file(
            repository_id=repository_id,
            file_path=file_path,
        )

        prompt = RepositoryPrompt.explain_class(
            file_path=file.path,
            class_name=class_name,
            content=file.content,
        )

        response = await self.provider.generate(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        )

        return response["answer"]

    # ==========================================================
    # Generate Documentation
    # ==========================================================

    async def generate_documentation(
        self,
        *,
        repository_id: UUID,
        file_path: str,
    ) -> str:
        """
        Generate documentation for a repository file.
        """

        file = self._get_file(
            repository_id=repository_id,
            file_path=file_path,
        )

        prompt = RepositoryPrompt.generate_docs(
            file_path=file.path,
            content=file.content,
        )

        response = await self.provider.generate(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        )

        return response["answer"]

    # ==========================================================
    # Review Code
    # ==========================================================

    async def review_code(
        self,
        *,
        repository_id: UUID,
        file_path: str,
    ) -> str:
        """
        Perform an AI code review.
        """

        file = self._get_file(
            repository_id=repository_id,
            file_path=file_path,
        )

        prompt = RepositoryPrompt.review_code(
            file_path=file.path,
            content=file.content,
        )

        response = await self.provider.generate(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        )

        return response["answer"]

    # ==========================================================
    # Generate Unit Tests
    # ==========================================================

    def generate_tests(
        self,
        *,
        repository_id: UUID,
        file_path: str,
    ) -> str:
        """
        Generate unit tests for a repository file.
        """

        file = self._get_file(
            repository_id=repository_id,
            file_path=file_path,
        )

        prompt = RepositoryPrompt.generate_tests(
            file_path=file.path,
            content=file.content,
        )

        return self.llm_service.generate(
            prompt=prompt,
        )

    # ==========================================================
    # Refactor Code
    # ==========================================================

    async def refactor_code(
        self,
        *,
        repository_id: UUID,
        file_path: str,
    ) -> str:
        """
        Generate refactored code.
        """

        file = self._get_file(
            repository_id=repository_id,
            file_path=file_path,
        )

        prompt = RepositoryPrompt.refactor_code(
            file_path=file.path,
            content=file.content,
        )

        response = await self.provider.generate(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        )

        return response["answer"]

    # ==========================================================
    # Generic Repository Search
    # ==========================================================

    def search(
        self,
        *,
        repository_id: UUID,
        query: str,
        top_k: int = 10,
    ):
        """
        AI semantic repository search.
        """

        return self.search_service.search(
            repository_id=repository_id,
            query=query,
            top_k=top_k,
        )


    # ==========================================================
    # Helpers
    # ==========================================================

    def _get_file(
        self,
        *,
        repository_id: UUID,
        file_path: str,
    ):
        """
        Load a repository file.
        """

        return self.file_service.get_file(
            repository_id=repository_id,
            path=file_path,
        )