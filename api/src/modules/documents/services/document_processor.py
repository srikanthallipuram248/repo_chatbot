"""
Enterprise Document Processing Orchestrator.

Generic ingestion pipeline:

    Document
        ↓
    Validate
        ↓
    Extract text
        ↓
    Clean text
        ↓
    Chunk
        ↓
    Generate embeddings
        ↓
    Store chunks in PostgreSQL
        ↓
    Index vectors in Qdrant
        ↓
    READY

This processor is intentionally file-type agnostic.

TextExtractor owns file-format handling.
ChunkingService owns chunk generation.
IndexingService owns embeddings and vector indexing.

The same pipeline is used for:
    - uploaded documents
    - Google Drive imported documents
    - future document sources
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from src.modules.documents.enums.document_status import DocumentStatus
from src.modules.documents.repositories.document_repository import (
    DocumentRepository,
)
from src.modules.documents.services.chunking_service import (
    ChunkingService,
)
from src.modules.documents.services.indexing_service import (
    IndexingService,
)
from src.modules.documents.services.text_cleaner import (
    TextCleaner,
)
from src.modules.documents.services.text_extractor import (
    TextExtractor,
)


logger = logging.getLogger(__name__)


class DocumentProcessor:
    """
    Generic document ingestion orchestrator.

    Responsibilities
    ----------------
    1. Load document
    2. Validate source file
    3. Mark document as PROCESSING
    4. Extract text
    5. Clean extracted text
    6. Generate chunks
    7. Generate embeddings
    8. Persist chunks
    9. Index chunks in Qdrant
    10. Mark document READY

    This class contains NO file-specific or question-specific logic.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.repository = DocumentRepository(db)

        self.extractor = TextExtractor()
        self.cleaner = TextCleaner()
        self.chunker = ChunkingService()
        self.indexer = IndexingService(db)

    # ==========================================================
    # PUBLIC API
    # ==========================================================

    async def process_document(
        self,
        document_id: int,
    ) -> None:
        """
        Process one document from storage through vector indexing.

        This method is safe to use for:
            - normal uploads
            - Google Drive imports
            - future external sources
        """

        logger.info(
            "Document processing started | document_id=%s",
            document_id,
        )

        document = self.repository.get_by_id(
            document_id
        )

        if document is None:
            raise ValueError(
                f"Document {document_id} not found."
            )

        try:
            # --------------------------------------------------
            # 1. Validate document source
            # --------------------------------------------------

            file_path = self._validate_document(
                document
            )

            logger.info(
                "Document source validated | "
                "document_id=%s path=%s",
                document.id,
                file_path,
            )

            # --------------------------------------------------
            # 2. Mark PROCESSING
            # --------------------------------------------------

            self._mark_processing(
                document
            )

            # --------------------------------------------------
            # 3. Extract
            # --------------------------------------------------

            logger.info(
                "Extracting document text | document_id=%s",
                document.id,
            )

            extracted_text = self.extractor.extract(
                str(file_path)
            )

            if not isinstance(
                extracted_text,
                str,
            ):
                raise ValueError(
                    "Text extractor returned invalid data."
                )

            logger.info(
                "Text extraction completed | "
                "document_id=%s characters=%d",
                document.id,
                len(extracted_text),
            )

            # --------------------------------------------------
            # 4. Clean
            # --------------------------------------------------

            cleaned_text = self.cleaner.clean(
                extracted_text
            )

            if not isinstance(
                cleaned_text,
                str,
            ):
                raise ValueError(
                    "Text cleaner returned invalid data."
                )

            cleaned_text = cleaned_text.strip()

            if not cleaned_text:
                raise ValueError(
                    "No readable text detected in document."
                )

            logger.info(
                "Text cleaning completed | "
                "document_id=%s characters=%d",
                document.id,
                len(cleaned_text),
            )

            # --------------------------------------------------
            # 5. Chunk
            # --------------------------------------------------

            chunks = self.chunker.chunk(
                text=cleaned_text
            )

            if not chunks:
                raise ValueError(
                    "No chunks were generated."
                )

            valid_chunks = [
                chunk
                for chunk in chunks
                if (
                    getattr(chunk, "text", None)
                    and chunk.text.strip()
                )
            ]

            if not valid_chunks:
                raise ValueError(
                    "Chunking produced no valid text chunks."
                )

            logger.info(
                "Chunking completed | "
                "document_id=%s chunks=%d",
                document.id,
                len(valid_chunks),
            )

            # --------------------------------------------------
            # 6. Update document extraction information
            # --------------------------------------------------

            document.extracted_text = cleaned_text
            document.total_chunks = len(
                valid_chunks
            )
            document.knowledge_type = (
                self._knowledge_type(
                    file_path
                )
            )

            self.repository.update(
                document
            )

            # --------------------------------------------------
            # 7. Generate embeddings + index Qdrant
            # --------------------------------------------------

            logger.info(
                "Indexing document | "
                "document_id=%s chunks=%d",
                document.id,
                len(valid_chunks),
            )

            indexed_count = (
                await self.indexer.index_document(
                    document=document,
                    chunks=valid_chunks,
                    metadata={
                        "knowledge_type": (
                            document.knowledge_type
                        ),
                        "source": "document",
                    },
                )
            )

            if indexed_count <= 0:
                raise ValueError(
                    "Document indexing produced no indexed chunks."
                )

            if indexed_count != len(valid_chunks):
                raise ValueError(
                    "Indexed chunk count mismatch: "
                    f"expected={len(valid_chunks)} "
                    f"actual={indexed_count}"
                )

            # --------------------------------------------------
            # 8. Mark READY
            # --------------------------------------------------

            document.processing_status = (
                DocumentStatus.READY.value
            )

            document.processing_error = None

            self.repository.update(
                document
            )

            logger.info(
                "Document processing completed | "
                "document_id=%s chunks=%d status=READY",
                document.id,
                indexed_count,
            )

        except Exception as exc:

            logger.exception(
                "Document processing failed | "
                "document_id=%s error=%s",
                document_id,
                exc,
            )

            self._mark_failed(
                document,
                str(exc),
            )

            raise

    # ==========================================================
    # VALIDATION
    # ==========================================================

    @staticmethod
    def _validate_document(
        document: Any,
    ) -> Path:
        """
        Validate that the document has a usable local file.

        Google Drive imports are expected to be downloaded
        to local storage before this processor is called.
        """

        raw_path = getattr(
            document,
            "file_path",
            None,
        )

        if not raw_path:
            raise ValueError(
                "Document does not contain a file path."
            )

        path = Path(
            str(raw_path)
        )

        if not path.exists():
            raise FileNotFoundError(
                f"Document file does not exist: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Document path is not a file: {path}"
            )

        if path.stat().st_size <= 0:
            raise ValueError(
                f"Document file is empty: {path}"
            )

        return path

    # ==========================================================
    # PROCESSING STATUS
    # ==========================================================

    def _mark_processing(
        self,
        document: Any,
    ) -> None:
        """
        Mark document as currently being processed.
        """

        document.processing_status = (
            DocumentStatus.PROCESSING.value
        )

        document.processing_error = None

        self.repository.update(
            document
        )

    # ==========================================================
    # FAILED STATUS
    # ==========================================================

    def _mark_failed(
        self,
        document: Any,
        error: str,
    ) -> None:
        """
        Mark document as failed while preserving
        the original processing error.
        """

        document.processing_status = (
            DocumentStatus.FAILED.value
        )

        document.processing_error = (
            error[:4000]
            if error
            else "Unknown document processing error."
        )

        try:
            self.repository.update(
                document
            )
        except Exception:
            logger.exception(
                "Failed to persist document failure status | "
                "document_id=%s",
                getattr(
                    document,
                    "id",
                    None,
                ),
            )

    # ==========================================================
    # KNOWLEDGE TYPE
    # ==========================================================

    @staticmethod
    def _knowledge_type(
        file_path: Path,
    ) -> str:
        """
        Determine the broad knowledge type from
        the file extension.

        This is intentionally generic and is used
        only for retrieval metadata/routing.
        """

        extension = (
            file_path.suffix
            .lower()
            .lstrip(".")
        )

        if extension in {
            "csv",
            "xlsx",
            "xls",
        }:
            return "structured"

        if extension in {
            "png",
            "jpg",
            "jpeg",
            "bmp",
            "gif",
            "webp",
            "tif",
            "tiff",
        }:
            return "image"

        return "document"