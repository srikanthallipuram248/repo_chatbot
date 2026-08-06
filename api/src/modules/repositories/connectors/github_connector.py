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

        print("\n========== GITHUB CONNECTOR ==========")
        print("Repository ID :", repository_id)
        print("Source URL    :", source)

        repo_path = (
            Path("storage")
            / "repositories"
            / str(repository_id)
        )

        print("Repository Path :", repo_path)

        if repo_path.exists():
            print("Repository already exists.")
            print("======================================\n")
            return str(repo_path)

        repo_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        print("Starting git clone...")

        try:
            result = subprocess.run(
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

            print("Git Clone Successful")
            print(result.stdout)

        except subprocess.CalledProcessError as ex:

            print("Git Clone Failed")
            print(ex.stdout)
            print(ex.stderr)

            raise RuntimeError(
                f"Failed to clone GitHub repository: {ex.stderr}"
            ) from ex

        print("Repository cloned to:", repo_path)
        print("======================================\n")

        return str(repo_path)