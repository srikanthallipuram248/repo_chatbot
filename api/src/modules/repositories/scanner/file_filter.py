from __future__ import annotations

from pathlib import Path


class FileFilter:
    """
    Generic repository file filter.

    Responsibilities
    ----------------
    - Ignore dependency directories
    - Ignore build/cache directories
    - Ignore generated artifacts
    - Ignore lock files
    - Ignore logs
    - Ignore source maps
    - Ignore unsupported files
    - Ignore binary files
    - Ignore oversized files

    This filter is repository-provider independent.

    It works the same for:

        GitHub
        GitLab
        Bitbucket
        Azure DevOps
        Local repositories
        Future providers
    """

    # ============================================================
    # File Size
    # ============================================================

    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

    # ============================================================
    # Ignored Directories
    # ============================================================

    IGNORE_DIRECTORIES = {
        # --------------------------------------------------------
        # Git / VCS
        # --------------------------------------------------------

        ".git",
        ".hg",
        ".svn",

        # --------------------------------------------------------
        # IDE
        # --------------------------------------------------------

        ".idea",
        ".vscode",

        # --------------------------------------------------------
        # Python
        # --------------------------------------------------------

        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".tox",
        ".nox",
        ".hypothesis",
        "venv",
        ".venv",
        "env",
        ".env",
        ".python-version",

        # --------------------------------------------------------
        # JavaScript / TypeScript
        # --------------------------------------------------------

        "node_modules",
        ".next",
        ".nuxt",
        ".turbo",
        ".parcel-cache",
        ".svelte-kit",
        ".vite",

        # --------------------------------------------------------
        # Build
        # --------------------------------------------------------

        "build",
        "dist",
        "target",
        "out",
        "bin",
        "obj",

        # --------------------------------------------------------
        # Package / Tool caches
        # --------------------------------------------------------

        ".cache",
        ".gradle",
        ".cargo",
        ".npm",
        ".yarn",

        # --------------------------------------------------------
        # Coverage / Testing
        # --------------------------------------------------------

        "coverage",
        "htmlcov",
        ".nyc_output",
        ".pytest_cache",

        # --------------------------------------------------------
        # Generated / Temporary
        # --------------------------------------------------------

        "generated",
        "generated-code",
        "generated_code",
        "gen",
        "tmp",
        "temp",

        # --------------------------------------------------------
        # Framework-specific generated directories
        # --------------------------------------------------------

        ".angular",
        ".expo",
        ".parcel-cache",
        ".webpack",

        # --------------------------------------------------------
        # OS
        # --------------------------------------------------------

        ".DS_Store",
        "Thumbs.db",
    }

    # ============================================================
    # Ignored Files
    # ============================================================

    IGNORE_FILES = {
        # --------------------------------------------------------
        # Lock files
        # --------------------------------------------------------

        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "bun.lockb",
        "bun.lock",
        "npm-shrinkwrap.json",

        "poetry.lock",
        "Pipfile.lock",

        "Cargo.lock",

        "composer.lock",

        "Gemfile.lock",

        "go.sum",

        # --------------------------------------------------------
        # Logs
        # --------------------------------------------------------

        "npm-debug.log",
        "yarn-error.log",
        "yarn-debug.log",
        "pnpm-debug.log",

        # --------------------------------------------------------
        # OS
        # --------------------------------------------------------

        ".DS_Store",
        "Thumbs.db",
    }

    # ============================================================
    # Ignored File Patterns
    # ============================================================

    IGNORE_SUFFIXES = {
        # Source maps
        ".map",

        # Compiled binaries
        ".pyc",
        ".pyo",
        ".class",

        # Temporary files
        ".tmp",
        ".temp",
        ".bak",
        ".swp",
        ".swo",

        # OS artifacts
        ".dll",
        ".exe",
        ".so",
        ".dylib",
        ".bin",

        # Archives
        ".zip",
        ".tar",
        ".gz",
        ".7z",
        ".rar",

        # Images
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".bmp",
        ".ico",
        ".webp",
        ".tiff",

        # Audio
        ".mp3",
        ".wav",
        ".ogg",

        # Video
        ".mp4",
        ".avi",
        ".mov",
        ".mkv",

        # Fonts
        ".woff",
        ".woff2",
        ".ttf",
        ".otf",
    }

    # ============================================================
    # Generated / Minified File Suffixes
    # ============================================================

    GENERATED_SUFFIXES = (
        ".generated.js",
        ".generated.ts",
        ".generated.jsx",
        ".generated.tsx",
        ".generated.css",
        ".generated.scss",

        ".gen.js",
        ".gen.ts",
        ".gen.py",
        ".gen.go",

        ".g.dart",
        ".designer.cs",
        ".designer.vb",
    )

    # ============================================================
    # Supported File Names
    # ============================================================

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

    # ============================================================
    # Supported Extensions
    # ============================================================

    SUPPORTED_EXTENSIONS = {
        # --------------------------------------------------------
        # Python
        # --------------------------------------------------------

        ".py",
        ".pyi",

        # --------------------------------------------------------
        # JavaScript / TypeScript
        # --------------------------------------------------------

        ".js",
        ".jsx",
        ".mjs",
        ".cjs",
        ".ts",
        ".tsx",
        ".mts",
        ".cts",

        # --------------------------------------------------------
        # JVM
        # --------------------------------------------------------

        ".java",
        ".kt",
        ".kts",
        ".scala",
        ".groovy",

        # --------------------------------------------------------
        # .NET
        # --------------------------------------------------------

        ".cs",
        ".fs",
        ".fsx",
        ".vb",

        # --------------------------------------------------------
        # Go / Rust
        # --------------------------------------------------------

        ".go",
        ".rs",

        # --------------------------------------------------------
        # C / C++
        # --------------------------------------------------------

        ".c",
        ".h",
        ".cpp",
        ".cc",
        ".cxx",
        ".hpp",
        ".hh",

        # --------------------------------------------------------
        # Mobile
        # --------------------------------------------------------

        ".swift",
        ".dart",

        # --------------------------------------------------------
        # Backend
        # --------------------------------------------------------

        ".php",
        ".rb",
        ".rake",

        # --------------------------------------------------------
        # Web
        # --------------------------------------------------------

        ".html",
        ".htm",
        ".css",
        ".scss",
        ".sass",
        ".less",

        # --------------------------------------------------------
        # Config
        # --------------------------------------------------------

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

        # --------------------------------------------------------
        # Infrastructure
        # --------------------------------------------------------

        ".tf",
        ".tfvars",

        # --------------------------------------------------------
        # Database
        # --------------------------------------------------------

        ".sql",

        # --------------------------------------------------------
        # Documentation
        # --------------------------------------------------------

        ".md",
        ".mdx",
        ".rst",
        ".txt",

        # --------------------------------------------------------
        # Data
        # --------------------------------------------------------

        ".csv",
        ".tsv",

        # --------------------------------------------------------
        # XML
        # --------------------------------------------------------

        ".xml",
        ".xsd",
    }

    # ============================================================
    # Public API
    # ============================================================

    @classmethod
    def should_skip(
        cls,
        path: Path,
    ) -> bool:
        """
        Return True when a file should not enter the
        repository analysis pipeline.
        """

        if cls._is_ignored_directory(path):
            return True

        if cls._is_ignored_file(path):
            return True

        if cls._is_generated_file(path):
            return True

        if cls._is_ignored_suffix(path):
            return True

        if not cls._is_supported(path):
            return True

        if cls._is_binary(path):
            return True

        if cls._is_too_large(path):
            return True

        return False

    # ============================================================
    # Directory Filtering
    # ============================================================

    @classmethod
    def _is_ignored_directory(
        cls,
        path: Path,
    ) -> bool:
        """
        Check every directory component.

        Comparison is case-insensitive so repositories containing
        Node_Modules / NODE_MODULES are handled consistently.
        """

        ignored = {
            item.lower()
            for item in cls.IGNORE_DIRECTORIES
        }

        return any(
            part.lower() in ignored
            for part in path.parts
        )

    # ============================================================
    # File Filtering
    # ============================================================

    @classmethod
    def _is_ignored_file(
        cls,
        path: Path,
    ) -> bool:
        filename = path.name.lower()

        ignored_files = {
            item.lower()
            for item in cls.IGNORE_FILES
        }

        if filename in ignored_files:
            return True

        return False

    # ============================================================
    # Generated Files
    # ============================================================

    @classmethod
    def _is_generated_file(
        cls,
        path: Path,
    ) -> bool:
        """
        Detect generated/minified source files.

        Important:
        Normal bootstrap.js is NOT skipped.
        """

        filename = path.name.lower()

        # --------------------------------------------------------
        # Explicit generated suffixes
        # --------------------------------------------------------

        for suffix in cls.GENERATED_SUFFIXES:
            if filename.endswith(
                suffix.lower()
            ):
                return True

        # --------------------------------------------------------
        # Minified files
        # --------------------------------------------------------

        if ".min." in filename:
            return True

        # --------------------------------------------------------
        # Common generated naming
        # --------------------------------------------------------

        generated_markers = (
            ".bundle.",
            ".chunk.",
            ".webpack.",
            ".rollup.",
        )

        if any(
            marker in filename
            for marker in generated_markers
        ):
            return True

        return False

    # ============================================================
    # Suffix Filtering
    # ============================================================

    @classmethod
    def _is_ignored_suffix(
        cls,
        path: Path,
    ) -> bool:
        return (
            path.suffix.lower()
            in cls.IGNORE_SUFFIXES
        )

    # ============================================================
    # Supported Files
    # ============================================================

    @classmethod
    def _is_supported(
        cls,
        path: Path,
    ) -> bool:
        filename = path.name.lower()

        if filename in {
            item.lower()
            for item in cls.SUPPORTED_FILE_NAMES
        }:
            return True

        return (
            path.suffix.lower()
            in cls.SUPPORTED_EXTENSIONS
        )

    # ============================================================
    # Binary Detection
    # ============================================================

    @classmethod
    def _is_binary(
        cls,
        path: Path,
    ) -> bool:
        """
        Lightweight binary detection.

        We only inspect a small prefix of the file.

        This prevents binary files from reaching parsers even
        when their extension happens to look supported.
        """

        try:
            with path.open(
                "rb"
            ) as file:
                sample = file.read(4096)

        except OSError:
            return True

        if not sample:
            return False

        # NULL bytes are a strong binary indicator.
        if b"\x00" in sample:
            return True

        # Calculate the percentage of non-text bytes.
        suspicious = 0

        for byte in sample:
            if byte in (
                9,      # tab
                10,     # newline
                13,     # carriage return
            ):
                continue

            if 32 <= byte <= 126:
                continue

            # UTF-8 continuation / multibyte bytes.
            if byte >= 128:
                continue

            suspicious += 1

        ratio = (
            suspicious / len(sample)
        )

        return ratio > 0.30

    # ============================================================
    # File Size
    # ============================================================

    @classmethod
    def _is_too_large(
        cls,
        path: Path,
    ) -> bool:
        try:
            return (
                path.stat().st_size
                > cls.MAX_FILE_SIZE
            )

        except OSError:
            return True