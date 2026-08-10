from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from src.modules.repositories.connectors.base_connector import (
    BaseRepositoryConnector,
)


class GitHubConnector(BaseRepositoryConnector):
    """
    GitHub repository connector.

    Responsibilities
    ----------------
    - Clone public/private GitHub repositories using git
    - Reuse an already cloned repository
    - Prevent authentication prompts from hanging processing
    - Apply a clone timeout
    - Return the local repository path
    """

    CLONE_TIMEOUT_SECONDS = 300

    def fetch(
        self,
        source: str,
        repository_id: str,
    ) -> str:
        """
        Clone a GitHub repository and return its local path.
        """

        source = str(source).strip()
        repository_id = str(repository_id).strip()

        if not source:
            raise ValueError(
                "GitHub repository URL cannot be empty."
            )

        if not repository_id:
            raise ValueError(
                "Repository ID cannot be empty."
            )

        print(
            "\n========== GITHUB CONNECTOR =========="
        )
        print(
            "Repository ID :",
            repository_id,
        )
        print(
            "Source URL    :",
            source,
        )

        # --------------------------------------------------
        # Repository storage
        # --------------------------------------------------

        repo_path = (
            Path("storage")
            / "repositories"
            / repository_id
        )

        repo_path = repo_path.resolve()

        print(
            "Repository Path :",
            repo_path,
        )

        # --------------------------------------------------
        # Existing repository
        # --------------------------------------------------

        if repo_path.exists():

            if (
                repo_path / ".git"
            ).exists():

                print(
                    "Repository already exists."
                )

                print(
                    "======================================\n"
                )

                return str(repo_path)

            # Directory exists but is not a valid
            # Git repository. Remove it before cloning.

            print(
                "Existing repository directory is invalid."
            )

            print(
                "Removing incomplete repository..."
            )

            shutil.rmtree(
                repo_path,
            )

        repo_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        # --------------------------------------------------
        # Verify Git
        # --------------------------------------------------

        git_executable = shutil.which(
            "git"
        )

        if git_executable is None:
            raise RuntimeError(
                "Git executable was not found in PATH. "
                "Install Git and make sure 'git' is available "
                "from the backend process."
            )

        print(
            "Git executable :",
            git_executable,
        )

        # --------------------------------------------------
        # Clone
        # --------------------------------------------------

        command = [
            git_executable,
            "clone",
            "--depth",
            "1",
            source,
            str(repo_path),
        ]

        print(
            "Starting git clone..."
        )

        print(
            "Clone timeout :",
            self.CLONE_TIMEOUT_SECONDS,
            "seconds",
        )

        # Prevent git from waiting forever for credentials.
        environment = os.environ.copy()

        environment[
            "GIT_TERMINAL_PROMPT"
        ] = "0"

        try:

            result = subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
                timeout=self.CLONE_TIMEOUT_SECONDS,
                env=environment,
            )

            print(
                "Git Clone Successful"
            )

            if result.stdout:
                print(
                    result.stdout
                )

            if result.stderr:
                print(
                    result.stderr
                )

        except subprocess.TimeoutExpired as exc:

            print(
                "Git Clone Timed Out"
            )

            # Remove incomplete clone.
            if repo_path.exists():
                shutil.rmtree(
                    repo_path,
                    ignore_errors=True,
                )

            raise RuntimeError(
                (
                    "GitHub repository clone timed out "
                    f"after {self.CLONE_TIMEOUT_SECONDS} seconds."
                )
            ) from exc

        except subprocess.CalledProcessError as exc:

            print(
                "Git Clone Failed"
            )

            if exc.stdout:
                print(
                    exc.stdout
                )

            if exc.stderr:
                print(
                    exc.stderr
                )

            # Remove incomplete clone.
            if repo_path.exists():
                shutil.rmtree(
                    repo_path,
                    ignore_errors=True,
                )

            error_message = (
                exc.stderr
                or exc.stdout
                or "Unknown git clone error."
            ).strip()

            raise RuntimeError(
                f"Failed to clone GitHub repository: "
                f"{error_message}"
            ) from exc

        except OSError as exc:

            print(
                "Unable to execute Git."
            )

            if repo_path.exists():
                shutil.rmtree(
                    repo_path,
                    ignore_errors=True,
                )

            raise RuntimeError(
                f"Unable to execute git: {exc}"
            ) from exc

        # --------------------------------------------------
        # Validate result
        # --------------------------------------------------

        if not repo_path.exists():
            raise RuntimeError(
                "Git clone reported success, but "
                "the repository directory does not exist."
            )

        if not (
            repo_path / ".git"
        ).exists():

            raise RuntimeError(
                "Git clone reported success, but "
                "the cloned repository is invalid."
            )

        print(
            "Repository cloned to:",
            repo_path,
        )

        print(
            "======================================\n"
        )

        return str(repo_path)