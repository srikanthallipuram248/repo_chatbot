from __future__ import annotations

from pathlib import Path


class FileFilter:
    """
    Generic repository file filter.

    Responsibilities:
    - Ignore build/cache/vendor directories
    - Ignore lock/generated files
    - Ignore unsupported file types
    - Ignore oversized files
    """

    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

    IGNORE_DIRECTORIES = {
        # Git
        ".git",

        # IDE
        ".idea",
        ".vscode",

        # Python
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".tox",
        ".nox",
        "venv",
        ".venv",
        "env",

        # JavaScript
        "node_modules",
        ".next",
        ".nuxt",

        # Build
        "build",
        "dist",
        "target",
        "out",
        "bin",
        "obj",

        # Package managers
        ".cache",

        # Coverage
        "coverage",
        "htmlcov",

        # Java
        ".gradle",

        # Rust
        "target",

        # Misc
        ".DS_Store",
    }

    IGNORE_FILES = {
        # Lock files
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "bun.lockb",
        "poetry.lock",
        "Pipfile.lock",
        "Cargo.lock",

        # Logs
        "npm-debug.log",
        "yarn-error.log",
    }

    SUPPORTED_FILE_NAMES = {
        "dockerfile",
        "makefile",
        "readme",
        "readme.md",
        "license",
        ".gitignore",
        ".gitattributes",
        ".editorconfig",
    }

    SUPPORTED_EXTENSIONS = {
        # Python
        ".py",
        ".pyi",

        # JavaScript / TypeScript
        ".js",
        ".jsx",
        ".mjs",
        ".cjs",
        ".ts",
        ".tsx",

        # JVM
        ".java",
        ".kt",
        ".kts",
        ".scala",

        # .NET
        ".cs",

        # Go / Rust
        ".go",
        ".rs",

        # C / C++
        ".c",
        ".h",
        ".cpp",
        ".cc",
        ".cxx",
        ".hpp",

        # Mobile
        ".swift",
        ".dart",

        # Backend
        ".php",
        ".rb",

        # Web
        ".html",
        ".htm",
        ".css",
        ".scss",
        ".sass",
        ".less",

        # Config
        ".json",
        ".jsonc",
        ".yaml",
        ".yml",
        ".toml",
        ".ini",
        ".cfg",
        ".conf",
        ".properties",
        ".env",

        # Infra
        ".tf",
        ".tfvars",

        # Database
        ".sql",

        # Docs
        ".md",
        ".rst",
        ".txt",

        # Data
        ".csv",
        ".tsv",

        # XML
        ".xml",
        ".xsd",
    }

    @classmethod
    def should_skip(
        cls,
        path: Path,
    ) -> bool:

        if cls._is_ignored_directory(path):
            return True

        if cls._is_ignored_file(path):
            return True

        if not cls._is_supported(path):
            return True

        if cls._is_too_large(path):
            return True

        return False

    @classmethod
    def _is_ignored_directory(
        cls,
        path: Path,
    ) -> bool:
        return any(
            part in cls.IGNORE_DIRECTORIES
            for part in path.parts
        )

    @classmethod
    def _is_ignored_file(
        cls,
        path: Path,
    ) -> bool:

        if path.name in cls.IGNORE_FILES:
            return True

        if (
            path.name.startswith(".")
            and path.name.lower() not in cls.SUPPORTED_FILE_NAMES
        ):
            return True

        return False

    @classmethod
    def _is_supported(
        cls,
        path: Path,
    ) -> bool:

        filename = path.name.lower()

        if filename in cls.SUPPORTED_FILE_NAMES:
            return True

        return path.suffix.lower() in cls.SUPPORTED_EXTENSIONS

    @classmethod
    def _is_too_large(
        cls,
        path: Path,
    ) -> bool:

        try:
            return path.stat().st_size > cls.MAX_FILE_SIZE
        except OSError:
            return True