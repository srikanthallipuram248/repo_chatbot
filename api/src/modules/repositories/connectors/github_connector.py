from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse, urlunparse

from src.modules.repositories.connectors.base_connector import (
    BaseRepositoryConnector,
)


class GitHubConnector(BaseRepositoryConnector):
    """
    GitHub repository connector.

    Responsibilities
    ----------------
    - Validate GitHub repository URLs
    - Normalize GitHub repository URLs
    - Remove tracking/query parameters
    - Clone public/private GitHub repositories using git
    - Reuse an already cloned repository
    - Prevent authentication prompts from hanging processing
    - Apply a clone timeout
    - Return the local repository path

    Examples accepted:

        https://github.com/fastapi/fastapi
        https://github.com/fastapi/fastapi/
        https://github.com/fastapi/fastapi.git
        https://github.com/fastapi/fastapi?utm_source=chatgpt.com
        https://www.github.com/fastapi/fastapi?ref=test

    Examples rejected:

        https://github.com/
        https://github.com/fastapi
        https://github.com/fastapi/fastapi/tree/master
        https://github.com/fastapi/fastapi/issues
        https://google.com/fastapi/fastapi
        fastapi/fastapi
    """

    CLONE_TIMEOUT_SECONDS = 300

    # ============================================================
    # Public API
    # ============================================================

    def fetch(
        self,
        source: str,
        repository_id: str,
    ) -> str:
        """
        Validate, normalize and clone a GitHub repository.

        Raises
        ------
        ValueError
            When the repository URL is invalid.

        RuntimeError
            When Git is unavailable or cloning fails.
        """

        source = str(source).strip()
        repository_id = str(repository_id).strip()

        # --------------------------------------------------------
        # Basic validation
        # --------------------------------------------------------

        if not source:
            raise ValueError(
                "GitHub repository URL cannot be empty. "
                "Please paste a valid GitHub repository link."
            )

        if not repository_id:
            raise ValueError(
                "Repository ID cannot be empty."
            )

        # --------------------------------------------------------
        # Normalize + validate URL
        # --------------------------------------------------------

        normalized_source = self.normalize_url(
            source,
        )

        print(
            "\n========== GITHUB CONNECTOR =========="
        )

        print(
            "Repository ID :",
            repository_id,
        )

        print(
            "Original URL  :",
            source,
        )

        print(
            "Normalized URL:",
            normalized_source,
        )

        # --------------------------------------------------------
        # Repository storage
        # --------------------------------------------------------

        repo_path = (
            Path("storage")
            / "repositories"
            / repository_id
        )

        repo_path = repo_path.resolve()

        print(
            "Repository Path:",
            repo_path,
        )

        # --------------------------------------------------------
        # Existing repository
        # --------------------------------------------------------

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

            print(
                "Existing repository directory is invalid."
            )

            print(
                "Removing incomplete repository..."
            )

            shutil.rmtree(
                repo_path,
                ignore_errors=True,
            )

        repo_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        # --------------------------------------------------------
        # Verify Git
        # --------------------------------------------------------

        git_executable = shutil.which(
            "git",
        )

        if git_executable is None:
            raise RuntimeError(
                "Git executable was not found. "
                "Please install Git and make sure "
                "'git' is available to the backend."
            )

        print(
            "Git executable:",
            git_executable,
        )

        # --------------------------------------------------------
        # Clone
        # --------------------------------------------------------

        command = [
            git_executable,
            "clone",
            "--depth",
            "1",
            normalized_source,
            str(repo_path),
        ]

        print(
            "Starting git clone..."
        )

        print(
            "Clone timeout:",
            self.CLONE_TIMEOUT_SECONDS,
            "seconds",
        )

        # Prevent Git from waiting forever for credentials.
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

            self._remove_incomplete_repository(
                repo_path,
            )

            raise RuntimeError(
                (
                    "GitHub repository clone timed out "
                    f"after {self.CLONE_TIMEOUT_SECONDS} seconds. "
                    "Please try again."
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

            self._remove_incomplete_repository(
                repo_path,
            )

            error_message = (
                exc.stderr
                or exc.stdout
                or "Unknown Git clone error."
            ).strip()

            # ----------------------------------------------------
            # Convert Git errors into user-friendly messages
            # ----------------------------------------------------

            user_message = (
                self._build_clone_error_message(
                    error_message,
                )
            )

            raise RuntimeError(
                user_message,
            ) from exc

        except OSError as exc:

            print(
                "Unable to execute Git."
            )

            self._remove_incomplete_repository(
                repo_path,
            )

            raise RuntimeError(
                f"Unable to execute Git: {exc}"
            ) from exc

        # --------------------------------------------------------
        # Validate clone result
        # --------------------------------------------------------

        if not repo_path.exists():
            raise RuntimeError(
                "Git clone reported success, but "
                "the repository directory does not exist."
            )

        if not (
            repo_path / ".git"
        ).exists():

            self._remove_incomplete_repository(
                repo_path,
            )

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

    # ============================================================
    # URL Normalization
    # ============================================================

    @classmethod
    def normalize_url(
        cls,
        source: str,
    ) -> str:
        """
        Normalize and validate a GitHub repository URL.

        Query parameters and fragments are intentionally removed.

        Example:

            https://github.com/fastapi/fastapi
                ?utm_source=chatgpt.com#readme

        becomes:

            https://github.com/fastapi/fastapi
        """

        source = str(
            source
        ).strip()

        if not source:
            raise ValueError(
                "GitHub repository URL cannot be empty. "
                "Please paste a valid GitHub repository link."
            )

        # --------------------------------------------------------
        # Parse URL
        # --------------------------------------------------------

        parsed = urlparse(
            source,
        )

        # --------------------------------------------------------
        # Require HTTP/HTTPS
        # --------------------------------------------------------

        if parsed.scheme.lower() not in {
            "http",
            "https",
        }:

            raise ValueError(
                (
                    "Invalid GitHub repository URL. "
                    "Please paste a complete GitHub URL, "
                    "for example: "
                    "https://github.com/fastapi/fastapi"
                )
            )

        # --------------------------------------------------------
        # Validate hostname
        # --------------------------------------------------------

        hostname = (
            parsed.hostname
            or ""
        ).lower()

        if hostname not in {
            "github.com",
            "www.github.com",
        }:

            raise ValueError(
                (
                    "Invalid GitHub repository URL. "
                    "The URL must point to github.com. "
                    "Example: "
                    "https://github.com/fastapi/fastapi"
                )
            )

        # --------------------------------------------------------
        # Extract path
        # --------------------------------------------------------

        path = (
            parsed.path
            or ""
        ).strip()

        path = path.strip(
            "/"
        )

        if not path:

            raise ValueError(
                (
                    "Invalid GitHub repository URL. "
                    "Please include the repository owner "
                    "and repository name. "
                    "Example: "
                    "https://github.com/fastapi/fastapi"
                )
            )

        # --------------------------------------------------------
        # Split repository path
        # --------------------------------------------------------

        parts = [
            part
            for part in path.split("/")
            if part
        ]

        # A normal GitHub repository URL must be:
        #
        # github.com/<owner>/<repository>
        #

        if len(parts) != 2:

            raise ValueError(
                (
                    "Invalid GitHub repository URL. "
                    "Please paste the repository's main URL, "
                    "not a branch, issue, pull request, or "
                    "file URL. Example: "
                    "https://github.com/fastapi/fastapi"
                )
            )

        owner = parts[0].strip()
        repository = parts[1].strip()

        if not owner or not repository:

            raise ValueError(
                (
                    "Invalid GitHub repository URL. "
                    "Repository owner and name are required."
                )
            )

        # --------------------------------------------------------
        # Remove .git
        # --------------------------------------------------------

        if repository.lower().endswith(
            ".git"
        ):

            repository = repository[
                :-4
            ]

        if not repository:

            raise ValueError(
                (
                    "Invalid GitHub repository URL. "
                    "Repository name is missing."
                )
            )

        # --------------------------------------------------------
        # Rebuild canonical URL
        #
        # Important:
        #
        # parsed.query is intentionally NOT included.
        # parsed.fragment is intentionally NOT included.
        # --------------------------------------------------------

        normalized = urlunparse(
            (
                "https",
                "github.com",
                f"/{owner}/{repository}",
                "",
                "",
                "",
            )
        )

        return normalized

    # ============================================================
    # Clone Error Handling
    # ============================================================

    @staticmethod
    def _build_clone_error_message(
        error_message: str,
    ) -> str:
        """
        Convert common Git errors into user-friendly messages.
        """

        lower_error = (
            error_message.lower()
        )

        # --------------------------------------------------------
        # Repository not found
        # --------------------------------------------------------

        if (
            "repository not found"
            in lower_error
            or "not found" in lower_error
        ):

            return (
                "GitHub repository was not found. "
                "Please check that the repository URL is correct "
                "and that the repository exists."
            )

        # --------------------------------------------------------
        # Authentication
        # --------------------------------------------------------

        if (
            "authentication failed"
            in lower_error
            or "could not read username"
            in lower_error
            or "permission denied"
            in lower_error
            or "authentication required"
            in lower_error
        ):

            return (
                "GitHub authentication failed. "
                "Please verify that you have access to this "
                "repository and that your Git credentials are "
                "configured correctly."
            )

        # --------------------------------------------------------
        # Invalid repository URL
        # --------------------------------------------------------

        if (
            "not a git repository"
            in lower_error
            or "invalid repository"
            in lower_error
            or "invalid url"
            in lower_error
        ):

            return (
                "The GitHub repository link is not valid. "
                "Please paste the repository's main URL, "
                "for example: "
                "https://github.com/fastapi/fastapi"
            )

        # --------------------------------------------------------
        # Generic
        # --------------------------------------------------------

        return (
            "Failed to clone the GitHub repository. "
            "Please verify the repository URL and make sure "
            "the repository is accessible."
        )

    # ============================================================
    # Cleanup
    # ============================================================

    @staticmethod
    def _remove_incomplete_repository(
        repo_path: Path,
    ) -> None:
        """
        Remove an incomplete clone safely.
        """

        if repo_path.exists():

            shutil.rmtree(
                repo_path,
                ignore_errors=True,
            )