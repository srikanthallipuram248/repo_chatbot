"""
Enterprise Document Processing Service

Pipeline

Document
    │
    ▼
Extract Text
    │
    ▼
Clean Text
    │
    ▼
Chunk Text
    │
    ▼
Generate Embeddings
    │
    ▼
Save Chunks
    │
    ▼
Index Qdrant
    │
    ▼
READY
"""

from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from src.modules.documents.enums.document_status import (
    DocumentStatus,
)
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
    Orchestrates the complete document ingestion pipeline.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

        self.repository = DocumentRepository(db)

        self.extractor = TextExtractor()

        self.cleaner = TextCleaner()

        self.chunker = ChunkingService()

        self.indexer = IndexingService(db)

    async def process_document(
        self,
        document_id: int,
    ) -> None:

        logger.info(
            "Starting processing for document %s",
            document_id,
        )

        document = self.repository.get_by_id(
            document_id
        )

        if document is None:

            logger.error(
                "Document %s not found.",
                document_id,
            )

            return

        try:

            # =====================================================
            # Mark Processing
            # =====================================================

            document.processing_status = (
                DocumentStatus.PROCESSING.value
            )

            document.processing_error = None

            self.repository.update(document)

            # =====================================================
            # Extract Text
            # =====================================================

            raw_text = self.extractor.extract(
                document.file_path
            )

            # =====================================================
            # Clean Text
            # =====================================================

            cleaned_text = self.cleaner.clean(
                raw_text
            )

            if not cleaned_text:

                logger.warning(
                    "No readable text found in document %s",
                    document.id,
                )

                document.processing_status = (
                    DocumentStatus.READY.value
                )

                document.processing_error = (
                    "No readable text detected."
                )

                document.extracted_text = ""

                document.total_chunks = 0

                self.repository.update(document)

                return

            # =====================================================
            # Chunk Text
            # =====================================================

            chunks = self.chunker.chunk(
                text=cleaned_text,
            )

            if not chunks:

                raise ValueError(
                    "No chunks were generated from the document."
                )

            logger.info(
                "Generated %d chunks for document %s",
                len(chunks),
                document.id,
            )

            # =====================================================
            # Save Metadata
            # =====================================================

            document.extracted_text = cleaned_text

            logger.info(
                "Extracted %d characters",
                len(cleaned_text),
            )

            document.total_chunks = len(chunks)

            logger.info(
                "Generated %d chunks",
                len(chunks),
            )

            # =====================================================
            # Index Document
            # =====================================================
            logger.info(
                "Starting vector indexing..."
            )

            await self.indexer.index_document(
                document=document,
                chunks=chunks,
            )

            logger.info(
                "Vector indexing completed."
            )

            # =====================================================
            # Mark Ready
            # =====================================================

            document.processing_status = (
                DocumentStatus.READY.value
            )

            document.processing_error = None

            self.repository.update(document)

            logger.info(
                "Document %s processed successfully.",
                document.id,
            )

            logger.info("=" * 80)
            logger.info("DOCUMENT PIPELINE COMPLETED")
            logger.info("Document ID : %s", document.id)
            logger.info("Status      : READY")
            logger.info("Chunks      : %d", document.total_chunks)
            logger.info("=" * 80)

        except Exception as exc:

            self.db.rollback()

            logger.exception(
                "Failed to process document %s",
                document_id,
            )

            failed_document = self.repository.get_by_id(
                document_id
            )

            if failed_document:

                failed_document.processing_status = (
                    DocumentStatus.FAILED.value
                )

                failed_document.processing_error = str(
                    exc
                )

                self.repository.update(
                    failed_document
                )

            raise