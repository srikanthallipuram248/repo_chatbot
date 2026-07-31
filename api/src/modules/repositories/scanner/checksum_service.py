from __future__ import annotations

import hashlib
from pathlib import Path


class ChecksumService:
    """
    Calculates SHA-256 checksums for repository files.

    Uses chunked reads to support large files without loading the
    entire file into memory.
    """

    CHUNK_SIZE = 64 * 1024  # 64 KB

    @classmethod
    def calculate(
        cls,
        path: Path,
    ) -> str:

        hasher = hashlib.sha256()

        with path.open("rb") as file:

            while chunk := file.read(cls.CHUNK_SIZE):
                hasher.update(chunk)

        return hasher.hexdigest()