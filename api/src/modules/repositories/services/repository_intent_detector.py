import re
from typing import Optional


class RepositoryIntentDetector:
    """
    Detect repository URLs from user messages.
    """

    REPOSITORY_PATTERN = re.compile(
        r"https?://(?:www\.)?"
        r"(github\.com|gitlab\.com|bitbucket\.org)"
        r"/[^\s]+",
        re.IGNORECASE,
    )

    @classmethod
    def is_repository_url(cls, text: str) -> bool:
        """
        Returns True if the message contains
        a supported repository URL.
        """
        return cls.REPOSITORY_PATTERN.search(text) is not None

    @classmethod
    def extract_repository_url(
        cls,
        text: str,
    ) -> Optional[str]:
        """
        Extract the first supported repository URL
        from the user message.
        """
        match = cls.REPOSITORY_PATTERN.search(text)

        if not match:
            return None

        return match.group(0)