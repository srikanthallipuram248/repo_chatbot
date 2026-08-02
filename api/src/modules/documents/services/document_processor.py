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
from pathlib import Path
from sqlalchemy.orm import Session
from typing import Any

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

        # Future Vision Service
        # self.vision_service = VisionService()
        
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
            # Extract Knowledge
            # =====================================================

            knowledge_metadata: dict[str, Any] = {}

            if self._is_image(document.file_path):

                logger.info(
                    "Image detected. Extracting knowledge..."
                )

                image_info = self.extractor.extract_image_information(
                    Path(document.file_path)
                )

                raw_text = image_info.get(
                    "ocr_text",
                    "",
                )

                knowledge_metadata = {
                    "knowledge_type": "image",
                    "ocr_text": raw_text,
                    "image_summary": image_info.get(
                        "image_summary",
                        "",
                    ),
                    "caption": image_info.get(
                        "caption",
                        "",
                    ),
                    "objects": image_info.get(
                        "objects",
                        [],
                    ),
                }

            else:

                raw_text = self.extractor.extract(
                    document.file_path
                )

                knowledge_metadata = {
                    "knowledge_type": "document",
                }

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
            
            document.knowledge_type = knowledge_metadata.get(
                "knowledge_type",
                "document",
            )

            logger.info(
                "Knowledge Type : %s",
                knowledge_metadata.get(
                    "knowledge_type",
                    "document",
                ),
            )

            logger.info(
                "Extracted Characters : %d",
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
            logger.info("Starting vector indexing...")

            print("\n==============================")
            print("DOCUMENT PROCESSOR")
            print("Document ID:", document.id)
            print("Chunks:", len(chunks))
            print("Calling IndexDocument()")
            print("==============================")

            await self.indexer.index_document(
                document=document,
                chunks=chunks,
                metadata=knowledge_metadata,
            )

            print("\n==============================")
            print("IndexDocument() Finished")
            print("==============================")

            logger.info("Vector indexing completed.")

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
            logger.info(
                "Knowledge   : %s",
                knowledge_metadata.get(
                    "knowledge_type",
                ),
            )

            logger.info(
                "Chunks      : %d",
                document.total_chunks,
            )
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
    
    def _is_image(
        self,
        file_path: str,
    ) -> bool:

        image_extensions = {
            ".png",
            ".jpg",
            ".jpeg",
            ".bmp",
            ".gif",
            ".webp",
            ".tiff",
        }

        return (
            Path(file_path)
            .suffix
            .lower()
            in image_extensions
        )


    def _is_pdf(
        self,
        file_path: str,
    ) -> bool:

        return (
            Path(file_path)
            .suffix.lower()
            == ".pdf"
        )