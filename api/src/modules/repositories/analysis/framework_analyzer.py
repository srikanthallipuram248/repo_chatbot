from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class FrameworkAnalysis:
    """
    Repository framework summary.
    """

    total_frameworks: int
    frameworks: list[str]


class FrameworkAnalyzer:
    """
    Detect frameworks and technologies used in a repository.
    """

    FRAMEWORK_KEYWORDS = {
        "Angular": ("@angular",),
        "Celery": ("celery",),
        "Django": ("django",),
        "Docker": ("docker",),
        "FastAPI": ("fastapi",),
        "Flask": ("flask",),
        "Groq": ("groq",),
        "Kubernetes": ("kubernetes",),
        "LangChain": ("langchain",),
        "LangGraph": ("langgraph",),
        "Milvus": ("milvus",),
        "MongoDB": ("mongodb", "pymongo"),
        "MySQL": ("mysql",),
        "Next.js": ("next",),
        "OpenAI": ("openai",),
        "Pinecone": ("pinecone",),
        "PostgreSQL": ("postgres", "psycopg"),
        "Pydantic": ("pydantic",),
        "Qdrant": ("qdrant",),
        "React": ("react",),
        "Redis": ("redis",),
        "SQLAlchemy": ("sqlalchemy",),
        "Vue": ("vue",),
    }

    CONFIG_FILES = {
        "requirements.txt",
        "pyproject.toml",
        "package.json",
        "Dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
    }

    SUPPORTED_SUFFIXES = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".json",
        ".toml",
        ".txt",
        ".yaml",
        ".yml",
    }

    def analyze(
        self,
        repository_path: str,
    ) -> FrameworkAnalysis:

        root = Path(repository_path)

        detected: set[str] = set()

        for file_path in self._candidate_files(root):

            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                ).lower()

            except OSError:
                continue

            for framework, keywords in self.FRAMEWORK_KEYWORDS.items():

                if framework in detected:
                    continue

                if any(
                    keyword in content
                    for keyword in keywords
                ):
                    detected.add(framework)

        frameworks = sorted(detected)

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
                file_path.name in self.CONFIG_FILES
                or file_path.suffix.lower() in self.SUPPORTED_SUFFIXES
            ):
                files.append(file_path)

        return files