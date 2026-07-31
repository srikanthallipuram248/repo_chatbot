from pathlib import Path

from src.modules.repositories.connectors.base_connector import (
    BaseRepositoryConnector,
)


class GitLabConnector(BaseRepositoryConnector):

    def fetch(
        self,
        source: str,
        repository_id: str,
    ) -> str:

        repo_path = (
            Path("storage")
            / "repositories"
            / repository_id
        )

        repo_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        return str(repo_path)