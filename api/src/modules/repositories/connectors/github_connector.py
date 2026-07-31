from pathlib import Path
import subprocess

from src.modules.repositories.connectors.base_connector import (
    BaseRepositoryConnector,
)


class GitHubConnector(BaseRepositoryConnector):

    def fetch(
        self,
        source: str,
        repository_id: str,
    ) -> str:

        repo_path = (
            Path("storage")
            / "repositories"
            / str(repository_id)
        )

        if repo_path.exists():
            return str(repo_path)

        repo_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        try:
            subprocess.run(
                [
                    "git",
                    "clone",
                    "--depth",
                    "1",
                    source,
                    str(repo_path),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

        except subprocess.CalledProcessError as ex:
            raise RuntimeError(
                f"Failed to clone GitHub repository: {ex.stderr}"
            ) from ex

        return str(repo_path)