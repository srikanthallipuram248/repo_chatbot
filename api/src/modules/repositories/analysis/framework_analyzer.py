from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

from src.core.logging import get_logger

logger = get_logger(__name__)


@dataclass(slots=True)
class FrameworkAnalysis:
    """
    Repository framework summary.
    """

    total_frameworks: int
    frameworks: list[str]


class FrameworkAnalyzer:
    """
    Detect frameworks, libraries, databases, AI stacks,
    ORMs and infrastructure technologies used in a repository.
    """

    FRAMEWORK_KEYWORDS = {

        # -------------------------------------------------
        # Python
        # -------------------------------------------------
        "FastAPI": ("fastapi",),
        "Flask": ("flask",),
        "Django": ("django",),
        "Celery": ("celery",),

        # -------------------------------------------------
        # AI
        # -------------------------------------------------
        "LangChain": ("langchain",),
        "LangGraph": ("langgraph",),
        "LlamaIndex": ("llama_index", "llamaindex"),
        "Haystack": ("haystack",),
        "OpenAI": ("openai",),
        "Groq": ("groq",),

        # -------------------------------------------------
        # JavaScript / TypeScript
        # -------------------------------------------------
        "React": ("react",),
        "Next.js": ("next",),
        "Angular": ("@angular",),
        "Vue": ("vue",),
        "Express": ("express",),
        "NestJS": ("@nestjs",),

        # -------------------------------------------------
        # Java
        # -------------------------------------------------
        "Spring": ("springframework",),
        "Spring Boot": ("spring-boot",),

        # -------------------------------------------------
        # .NET
        # -------------------------------------------------
        "ASP.NET": ("microsoft.aspnetcore",),

        # -------------------------------------------------
        # PHP
        # -------------------------------------------------
        "Laravel": ("laravel",),

        # -------------------------------------------------
        # Go
        # -------------------------------------------------
        "Gin": ("github.com/gin-gonic/gin",),
        "Fiber": ("github.com/gofiber/fiber",),
        "Echo": ("github.com/labstack/echo",),

        # -------------------------------------------------
        # Rust
        # -------------------------------------------------
        "Actix": ("actix-web",),
        "Rocket": ("rocket",),

        # -------------------------------------------------
        # Ruby
        # -------------------------------------------------
        "Ruby on Rails": ("rubyonrails",),

        # -------------------------------------------------
        # Databases
        # -------------------------------------------------
        "PostgreSQL": ("postgres", "psycopg"),
        "MongoDB": ("mongodb", "pymongo"),
        "Redis": ("redis",),
        "MySQL": ("mysql",),

        # -------------------------------------------------
        # ORM
        # -------------------------------------------------
        "SQLAlchemy": ("sqlalchemy",),
        "Prisma": ("prisma",),
        "TypeORM": ("typeorm",),

        # -------------------------------------------------
        # Vector DB
        # -------------------------------------------------
        "Qdrant": ("qdrant",),
        "Milvus": ("milvus",),
        "Pinecone": ("pinecone",),

        # -------------------------------------------------
        # Containers
        # -------------------------------------------------
        "Docker": ("docker",),
        "Kubernetes": ("kubernetes",),
    }

    CONFIG_FILES = {
        "requirements.txt",
        "pyproject.toml",
        "setup.py",
        "setup.cfg",
        "pipfile",

        "package.json",
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",

        "pom.xml",
        "build.gradle",
        "build.gradle.kts",

        "composer.json",

        "go.mod",

        "cargo.toml",

        "dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
    }

    SUPPORTED_SUFFIXES = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".java",
        ".kt",
        ".go",
        ".cs",
        ".php",
        ".rs",
        ".rb",
        ".json",
        ".yaml",
        ".yml",
        ".toml",
        ".xml",
        ".txt",
    }

    FILE_BASED_FRAMEWORKS = {
        "pom.xml": "Maven",
        "build.gradle": "Gradle",
        "build.gradle.kts": "Gradle",
        "go.mod": "Go Modules",
        "cargo.toml": "Cargo",
        "composer.json": "Composer",
        "package.json": "Node.js",
        "dockerfile": "Docker",
    }

    def analyze(
        self,
        repository_path: str,
    ) -> FrameworkAnalysis:

        started = time.perf_counter()

        root = Path(repository_path)

        logger.info(
            "Analyzing repository frameworks: %s",
            repository_path,
        )

        detected: set[str] = set()

        scanned_files = 0

        for file_path in self._candidate_files(root):

            scanned_files += 1

            self._detect_from_filename(
                file_path,
                detected,
            )

            try:

                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                ).lower()

            except OSError:
                continue

            self._detect_from_content(
                content,
                detected,
            )

        frameworks = sorted(detected)

        logger.info(
            (
                "Framework analysis completed | "
                "files=%d frameworks=%d time=%.2f ms"
            ),
            scanned_files,
            len(frameworks),
            (time.perf_counter() - started) * 1000,
        )

        logger.debug(
            "Detected frameworks: %s",
            ", ".join(frameworks),
        )

        return FrameworkAnalysis(
            total_frameworks=len(frameworks),
            frameworks=frameworks,
        )

    def _candidate_files(
        self,
        root: Path,
    ) -> list[Path]:

        files: list[Path] = []

        for file_path in root.rglob("*"):

            if not file_path.is_file():
                continue

            if (
                file_path.name.lower() in self.CONFIG_FILES
                or file_path.suffix.lower() in self.SUPPORTED_SUFFIXES
            ):
                files.append(file_path)

        return files

    def _detect_from_filename(
        self,
        file_path: Path,
        detected: set[str],
    ) -> None:

        framework = self.FILE_BASED_FRAMEWORKS.get(
            file_path.name.lower(),
        )

        if framework:
            detected.add(framework)

    def _detect_from_content(
        self,
        content: str,
        detected: set[str],
    ) -> None:

        for framework, keywords in self.FRAMEWORK_KEYWORDS.items():

            if framework in detected:
                continue

            if any(
                keyword.lower() in content
                for keyword in keywords
            ):
                detected.add(framework)