from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

from sqlalchemy.orm import Session

from src.ai.providers.base_vision_provider import (
    BaseVisionProvider,
    VisionResult,
)
from src.ai.providers.provider_factory import ProviderFactory
from src.core.logging import get_logger
from src.modules.documents.models.document_model import Document
from src.modules.ocr.models.ocr_result import OCRResult
from src.modules.ocr.services.ocr_service import OCRService
from src.modules.ocr.utils.file_validator import FileValidator
from src.modules.ocr.utils.image_utils import ImageUtils

logger = get_logger(__name__)


@dataclass(slots=True)
class ImageUnderstandingResult:
    """
    Normalized result produced from one or more uploaded images.

    OCR extracts readable text.
    Vision analyzes visual content.
    The service combines both as evidence for the AI layer.
    """

    success: bool
    message: str = ""

    extracted_text: str = ""
    visual_analysis: str = ""

    image_type: str = "unknown"

    ocr_confidence: float = 0.0
    vision_confidence: float = 0.0

    has_ocr_text: bool = False
    has_visual_content: bool = False

    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def has_content(self) -> bool:
        return self.has_ocr_text or self.has_visual_content

    @property
    def is_empty(self) -> bool:
        return not self.has_content


class ImageUnderstandingService:
    """
    Generic image understanding orchestration service.

    Supports:
        - normal images
        - screenshots
        - error screenshots
        - charts
        - tables
        - diagrams
        - architecture images
        - UI screenshots
        - code screenshots
        - scanned pages
        - multiple uploaded images

    Processing:
        uploaded image
             |
             +--> validation
             |
             +--> original image loading
             |
             +--> blank/empty detection
             |
             +--> OCR
             |
             +--> vision
             |
             +--> normalized evidence
             |
             +--> AI engine decides the final answer

    This service does NOT:
        - save uploaded files
        - create database records
        - perform document retrieval
        - generate the final chat answer
        - inspect question keywords
        - contain filename-specific rules
    """

    def __init__(
        self,
        *,
        db: Session | None = None,
        ocr_service: OCRService | None = None,
        vision_provider: BaseVisionProvider | None = None,
    ) -> None:
        self.db = db

        self._ocr_service = (
            ocr_service
            if ocr_service is not None
            else OCRService()
        )

        self._vision_provider = (
            vision_provider
            if vision_provider is not None
            else ProviderFactory.get_vision_provider()
        )

    # ==========================================================
    # Main Entry Point
    # ==========================================================

    async def execute(
        self,
        *,
        image_path: str | Path | None = None,
        image_paths: Sequence[str | Path] | None = None,
        image_ids: Sequence[int] | None = None,
        question: str | None = None,
        run_ocr: bool = True,
        run_vision: bool = True,
        **kwargs: Any,
    ) -> ImageUnderstandingResult:
        """
        Analyze uploaded image resources.

        The caller may provide:
            - image_path
            - image_paths
            - image_ids

        If image_ids are provided, they are resolved through the
        documents table using the stored file_path.

        The question is forwarded to the vision provider as context.
        It is never inspected for hardcoded intent rules.
        """

        paths = self._collect_paths(
            image_path=image_path,
            image_paths=image_paths,
            image_ids=image_ids,
        )

        if not paths:
            return ImageUnderstandingResult(
                success=False,
                message=(
                    "No uploaded image was provided. "
                    "Please upload an image."
                ),
                metadata={
                    "image_count": 0,
                },
            )

        if len(paths) == 1:
            return await self._analyze_single(
                image_path=paths[0],
                question=question,
                run_ocr=run_ocr,
                run_vision=run_vision,
                **kwargs,
            )

        return await self._analyze_multiple(
            image_paths=paths,
            question=question,
            run_ocr=run_ocr,
            run_vision=run_vision,
            **kwargs,
        )

    # ==========================================================
    # Single Image
    # ==========================================================

    async def _analyze_single(
        self,
        *,
        image_path: str | Path,
        question: str | None,
        run_ocr: bool,
        run_vision: bool,
        **kwargs: Any,
    ) -> ImageUnderstandingResult:
        path = Path(image_path)

        logger.info(
            "Image understanding started | file=%s",
            path,
        )

        # ------------------------------------------------------
        # 1. Validate upload
        # ------------------------------------------------------

        try:
            FileValidator.validate(path)
        except Exception as exc:
            logger.warning(
                "Image validation failed | file=%s | error=%s",
                path,
                exc,
            )

            return ImageUnderstandingResult(
                success=False,
                message=str(exc),
                metadata={
                    "file_name": path.name,
                    "validation_failed": True,
                },
            )

        # ------------------------------------------------------
        # 2. Load original image
        # ------------------------------------------------------

        try:
            original_image = ImageUtils.load_image(path)
        except Exception as exc:
            logger.exception(
                "Unable to load original image | file=%s",
                path,
            )

            return ImageUnderstandingResult(
                success=False,
                message=(
                    "Unable to read the uploaded image. "
                    "Please upload a valid image."
                ),
                metadata={
                    "file_name": path.name,
                    "error": str(exc),
                },
            )

        # ------------------------------------------------------
        # 3. Empty / blank image detection
        # ------------------------------------------------------

        if ImageUtils.is_empty(original_image):
            return ImageUnderstandingResult(
                success=True,
                message=(
                    "There is no content available in the "
                    "uploaded image. Please upload content "
                    "or a useful image."
                ),
                image_type="empty",
                metadata={
                    "file_name": path.name,
                    "image_count": 1,
                    "empty_detected": True,
                },
            )

        try:
            nearly_blank = ImageUtils.is_nearly_blank(
                original_image,
            )
        except AttributeError:
            # Backward compatibility if the installed ImageUtils
            # does not yet expose is_nearly_blank().
            nearly_blank = False
        except Exception:
            logger.exception(
                "Blank-image detection failed | file=%s",
                path,
            )
            nearly_blank = False

        if nearly_blank:
            logger.info(
                "Image appears blank | file=%s",
                path.name,
            )

            return ImageUnderstandingResult(
                success=True,
                message=(
                    "There is no useful content available "
                    "in this image. Please upload content "
                    "or a clearer, useful image."
                ),
                image_type="blank",
                metadata={
                    "file_name": path.name,
                    "image_count": 1,
                    "blank_detected": True,
                },
            )

        # ------------------------------------------------------
        # 4. OCR
        # ------------------------------------------------------

        ocr_result: OCRResult | None = None

        if run_ocr:
            try:
                ocr_result = self._ocr_service.extract_text(
                    image_path=path,
                )

            except Exception as exc:
                logger.exception(
                    "OCR failed during image understanding | file=%s",
                    path,
                )

                ocr_result = OCRResult.failure(
                    message=str(exc),
                )

        # ------------------------------------------------------
        # 5. Vision
        # ------------------------------------------------------

        vision_result: VisionResult | None = None

        if run_vision:
            try:
                vision_result = await self._vision_provider.analyze(
                    path,
                    prompt=question,
                    **kwargs,
                )

            except Exception as exc:
                logger.exception(
                    "Vision analysis failed | file=%s",
                    path,
                )

                vision_result = VisionResult.failure(
                    message=str(exc),
                )

        # ------------------------------------------------------
        # 6. Normalize evidence
        # ------------------------------------------------------

        extracted_text = ""

        if (
            ocr_result is not None
            and ocr_result.success
            and ocr_result.has_text
        ):
            extracted_text = (
                ocr_result.text or ""
            ).strip()

        visual_analysis = ""

        if (
            vision_result is not None
            and vision_result.success
            and vision_result.has_content
        ):
            visual_analysis = (
                vision_result.content or ""
            ).strip()

        has_ocr_text = bool(extracted_text)
        has_visual_content = bool(visual_analysis)

        image_type = "unknown"

        if vision_result is not None:
            image_type = (
                vision_result.image_type
                or "unknown"
            )

        # ------------------------------------------------------
        # 7. No useful evidence
        # ------------------------------------------------------

        if not has_ocr_text and not has_visual_content:
            logger.info(
                "No useful image evidence found | file=%s",
                path.name,
            )

            message = (
                "There is no useful content available "
                "from this image. Please upload content "
                "or a clearer, useful image."
            )

            if (
                vision_result is not None
                and vision_result.message
            ):
                message = vision_result.message

            elif (
                ocr_result is not None
                and ocr_result.message
            ):
                message = ocr_result.message

            return ImageUnderstandingResult(
                success=True,
                message=message,
                image_type=image_type,
                metadata={
                    "file_name": path.name,
                    "image_count": 1,
                    "ocr_success": (
                        ocr_result.success
                        if ocr_result is not None
                        else False
                    ),
                    "ocr_message": (
                        ocr_result.message
                        if ocr_result is not None
                        else ""
                    ),
                    "vision_success": (
                        vision_result.success
                        if vision_result is not None
                        else False
                    ),
                    "vision_message": (
                        vision_result.message
                        if vision_result is not None
                        else ""
                    ),
                },
            )

        # ------------------------------------------------------
        # 8. Build successful result
        # ------------------------------------------------------

        if has_ocr_text and has_visual_content:
            message = (
                "Image text and visual content "
                "were analyzed successfully."
            )
        elif has_ocr_text:
            message = (
                "Readable text was extracted "
                "from the image."
            )
        else:
            message = (
                "The visual content of the image "
                "was analyzed successfully."
            )

        result = ImageUnderstandingResult(
            success=True,
            message=message,
            extracted_text=extracted_text,
            visual_analysis=visual_analysis,
            image_type=image_type,
            ocr_confidence=(
                ocr_result.confidence
                if ocr_result is not None
                else 0.0
            ),
            vision_confidence=(
                vision_result.confidence
                if vision_result is not None
                else 0.0
            ),
            has_ocr_text=has_ocr_text,
            has_visual_content=has_visual_content,
            metadata={
                "file_name": path.name,
                "file_path": str(path),
                "file_size": path.stat().st_size,
                "image_count": 1,
                "ocr_success": (
                    ocr_result.success
                    if ocr_result is not None
                    else False
                ),
                "ocr_message": (
                    ocr_result.message
                    if ocr_result is not None
                    else ""
                ),
                "vision_success": (
                    vision_result.success
                    if vision_result is not None
                    else False
                ),
                "vision_message": (
                    vision_result.message
                    if vision_result is not None
                    else ""
                ),
            },
        )

        logger.info(
            "Image understanding completed | file=%s | "
            "ocr=%s | vision=%s | type=%s",
            path.name,
            has_ocr_text,
            has_visual_content,
            image_type,
        )

        return result

    # ==========================================================
    # Multiple Images
    # ==========================================================

    async def _analyze_multiple(
        self,
        *,
        image_paths: Sequence[str | Path],
        question: str | None,
        run_ocr: bool,
        run_vision: bool,
        **kwargs: Any,
    ) -> ImageUnderstandingResult:
        """
        Analyze multiple uploaded images independently and combine
        their evidence.

        One bad image does not discard successful results from the
        other images.
        """

        results: list[ImageUnderstandingResult] = []

        for image_path in image_paths:
            try:
                result = await self._analyze_single(
                    image_path=image_path,
                    question=question,
                    run_ocr=run_ocr,
                    run_vision=run_vision,
                    **kwargs,
                )
            except Exception as exc:
                logger.exception(
                    "Image analysis failed | file=%s",
                    image_path,
                )

                result = ImageUnderstandingResult(
                    success=False,
                    message=str(exc),
                    metadata={
                        "file_name": Path(image_path).name,
                    },
                )

            results.append(result)

        successful = [
            result
            for result in results
            if result.success
        ]

        extracted_parts: list[str] = []
        visual_parts: list[str] = []

        for index, result in enumerate(results, start=1):

            if result.extracted_text:
                extracted_parts.append(
                    f"[Image {index}]\n"
                    f"{result.extracted_text}"
                )

            if result.visual_analysis:
                visual_parts.append(
                    f"[Image {index}]\n"
                    f"{result.visual_analysis}"
                )

        extracted_text = "\n\n".join(
            extracted_parts
        )

        visual_analysis = "\n\n".join(
            visual_parts
        )

        has_ocr_text = bool(extracted_text)
        has_visual_content = bool(visual_analysis)

        if has_ocr_text or has_visual_content:
            message = (
                f"Analyzed {len(results)} uploaded images "
                "successfully."
            )
        elif results:
            message = (
                "There is no useful content available "
                "from the uploaded images. Please upload "
                "content or useful images."
            )
        else:
            message = (
                "No uploaded images were available."
            )

        confidences_ocr = [
            result.ocr_confidence
            for result in successful
            if result.has_ocr_text
        ]

        confidences_vision = [
            result.vision_confidence
            for result in successful
            if result.has_visual_content
        ]

        image_types = [
            result.image_type
            for result in successful
            if result.image_type != "unknown"
        ]

        return ImageUnderstandingResult(
            success=bool(successful) or bool(results),
            message=message,
            extracted_text=extracted_text,
            visual_analysis=visual_analysis,
            image_type=(
                image_types[0]
                if len(set(image_types)) == 1 and image_types
                else "multiple"
            ),
            ocr_confidence=(
                sum(confidences_ocr) / len(confidences_ocr)
                if confidences_ocr
                else 0.0
            ),
            vision_confidence=(
                sum(confidences_vision) / len(confidences_vision)
                if confidences_vision
                else 0.0
            ),
            has_ocr_text=has_ocr_text,
            has_visual_content=has_visual_content,
            metadata={
                "image_count": len(results),
                "successful_images": len(successful),
                "failed_images": (
                    len(results) - len(successful)
                ),
                "images": [
                    {
                        "file_name": result.metadata.get(
                            "file_name",
                            "",
                        ),
                        "image_type": result.image_type,
                        "has_ocr_text": result.has_ocr_text,
                        "has_visual_content": (
                            result.has_visual_content
                        ),
                        "success": result.success,
                        "message": result.message,
                    }
                    for result in results
                ],
            },
        )

    # ==========================================================
    # Convenience API
    # ==========================================================

    async def analyze(
        self,
        image_path: str | Path | None = None,
        image_paths: Sequence[str | Path] | None = None,
        image_ids: Sequence[int] | None = None,
        question: str | None = None,
        **kwargs: Any,
    ) -> ImageUnderstandingResult:
        """
        Public compatibility API.

        Supports:
            analyze(image_path=...)
            analyze(image_paths=[...])
            analyze(image_ids=[...])

        This keeps compatibility with the existing KnowledgeRouter
        and with callers that already use image_ids.
        """

        return await self.execute(
            image_path=image_path,
            image_paths=image_paths,
            image_ids=image_ids,
            question=question,
            **kwargs,
        )

    # ==========================================================
    # Resource Resolution
    # ==========================================================

    def _collect_paths(
        self,
        *,
        image_path: str | Path | None,
        image_paths: Sequence[str | Path] | None,
        image_ids: Sequence[int] | None,
    ) -> list[Path]:
        """
        Collect image paths from direct paths and document IDs.

        Database IDs are resolved through Document.file_path.
        No filename-specific logic is used.
        """

        paths: list[Path] = []

        if image_path is not None:
            paths.append(
                Path(image_path)
            )

        if image_paths:
            paths.extend(
                Path(path)
                for path in image_paths
                if path
            )

        if image_ids:
            paths.extend(
                self._resolve_image_ids(
                    image_ids,
                )
            )

        unique_paths: list[Path] = []
        seen: set[str] = set()

        for path in paths:
            key = str(
                path.resolve()
                if path.exists()
                else path
            )

            if key in seen:
                continue

            seen.add(key)
            unique_paths.append(path)

        return unique_paths

    def _resolve_image_ids(
        self,
        image_ids: Sequence[int],
    ) -> list[Path]:
        """
        Resolve uploaded image document IDs.

        The documents table remains the source of truth.
        Only records whose MIME type is image/* are accepted.
        """

        if self.db is None:
            logger.warning(
                "Cannot resolve image_ids because no database "
                "session was provided."
            )
            return []

        paths: list[Path] = []

        for image_id in image_ids:

            try:
                document = (
                    self.db.query(Document)
                    .filter(
                        Document.id == int(image_id)
                    )
                    .first()
                )

            except Exception:
                logger.exception(
                    "Failed to resolve image document | id=%s",
                    image_id,
                )
                continue

            if document is None:
                logger.warning(
                    "Uploaded image/document not found | id=%s",
                    image_id,
                )
                continue

            mime_type = (
                document.mime_type or ""
            ).strip().lower()

            if not mime_type.startswith("image/"):
                logger.warning(
                    "Document ID is not an image | id=%s | mime=%s",
                    image_id,
                    mime_type,
                )
                continue

            if not document.file_path:
                logger.warning(
                    "Image document has no file path | id=%s",
                    image_id,
                )
                continue

            paths.append(
                Path(document.file_path)
            )

        return paths