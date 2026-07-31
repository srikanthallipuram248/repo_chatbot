from __future__ import annotations

from pathlib import Path


class LanguageDetector:
    """
    Detects the language or file type for a repository file.

    Detection priority:
    1. Exact filename (Dockerfile, Makefile, etc.)
    2. File extension
    """

    FILE_NAMES = {
        "dockerfile": "Docker",
        "makefile": "Makefile",
        ".gitignore": "GitIgnore",
        ".gitattributes": "GitAttributes",
        ".editorconfig": "EditorConfig",
        ".env": "Environment",
        "license": "License",
        "readme": "Markdown",
        "readme.md": "Markdown",
    }

    EXTENSIONS = {
        # Python
        ".py": "Python",
        ".pyi": "Python",

        # JavaScript / TypeScript
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".mjs": "JavaScript",
        ".cjs": "JavaScript",

        ".ts": "TypeScript",
        ".tsx": "TypeScript",

        # JVM
        ".java": "Java",
        ".kt": "Kotlin",
        ".kts": "Kotlin",
        ".scala": "Scala",

        # .NET
        ".cs": "C#",

        # Go / Rust
        ".go": "Go",
        ".rs": "Rust",

        # C / C++
        ".c": "C",
        ".h": "C",
        ".cpp": "C++",
        ".cc": "C++",
        ".cxx": "C++",
        ".hpp": "C++",

        # Mobile
        ".swift": "Swift",
        ".dart": "Dart",

        # Web
        ".html": "HTML",
        ".htm": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".sass": "SASS",
        ".less": "LESS",

        # Backend
        ".php": "PHP",
        ".rb": "Ruby",

        # Database
        ".sql": "SQL",

        # Configuration
        ".json": "JSON",
        ".jsonc": "JSON",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".toml": "TOML",
        ".ini": "INI",
        ".cfg": "Config",
        ".conf": "Config",
        ".properties": "Properties",
        ".env": "Environment",

        # XML
        ".xml": "XML",
        ".xsd": "XML",

        # Infrastructure
        ".tf": "Terraform",
        ".tfvars": "Terraform",

        # Shell
        ".sh": "Shell",
        ".bash": "Shell",
        ".zsh": "Shell",
        ".ps1": "PowerShell",

        # Documentation
        ".md": "Markdown",
        ".rst": "reStructuredText",
        ".txt": "Text",

        # Data
        ".csv": "CSV",
        ".tsv": "TSV",

        # Others
        ".r": "R",
        ".lua": "Lua",
        ".zig": "Zig",
    }

    @classmethod
    def detect(
        cls,
        path: Path,
    ) -> str | None:
        """
        Detect language/file type from filename or extension.
        """

        filename = path.name.lower()

        language = cls.FILE_NAMES.get(filename)

        if language:
            return language

        return cls.EXTENSIONS.get(path.suffix.lower())