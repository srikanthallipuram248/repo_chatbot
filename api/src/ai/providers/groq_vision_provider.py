from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
from typing import Any

from groq import AsyncGroq

from src.ai.providers.base_vision_provider import (
    BaseVisionProvider,
    VisionResult,
)
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class GroqVisionProvider(BaseVisionProvider):
    """
    Groq-backed vision provider.

    Responsibilities
    ----------------
    - Accept user-uploaded images.
    - Validate image input.
    - Send the image to a vision-capable Groq model.
    - Return a normalized VisionResult.

    Configuration
    -------------
    settings.ai.GROQ_API_KEY
    settings.ai.GROQ_VISION_MODEL
    """

    SUPPORTED_IMAGE_TYPES = {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp",
        ".bmp",
        ".gif",
        ".tif",
        ".tiff",
    }

    SUPPORTED_IMAGE_MIME_TYPES = {
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/bmp",
        "image/gif",
        "image/tiff",
    }

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:

        # IMPORTANT:
        # Use centralized application settings.
        self._api_key = (
            api_key
            or settings.ai.GROQ_API_KEY
        )

        self._model = (
            model
            or settings.ai.GROQ_VISION_MODEL
            or settings.ai.GROQ_MODEL
        )

        self._client: AsyncGroq | None = None

        logger.info(
            "Groq Vision initialized | "
            "configured=%s | model=%s",
            bool(self._api_key),
            self._model,
        )

    # ======================================================
    # Provider Name
    # ======================================================

    @property
    def provider_name(self) -> str:
        return "GroqVision"

    # ======================================================
    # Client
    # ======================================================

    def _get_client(self) -> AsyncGroq:

        if self._client is not None:
            return self._client

        if not self._api_key:
            raise RuntimeError(
                "GROQ_API_KEY is not configured. "
                "Set GROQ_API_KEY in the .env file."
            )

        if not self._model:
            raise RuntimeError(
                "GROQ_VISION_MODEL is not configured."
            )

        self._client = AsyncGroq(
            api_key=self._api_key,
            timeout=settings.ai.LLM_TIMEOUT_SECONDS,
        )

        return self._client

    # ======================================================
    # Image Reader
    # ======================================================

    @classmethod
    def _read_image(
        cls,
        image: str | Path | bytes,
    ) -> tuple[bytes, str]:

        # --------------------------------------------------
        # Raw bytes
        # --------------------------------------------------

        if isinstance(image, bytes):

            if not image:
                raise ValueError(
                    "The uploaded image is empty."
                )

            # Bytes do not contain filename information.
            # Default to JPEG.
            return image, "image/jpeg"

        # --------------------------------------------------
        # File path
        # --------------------------------------------------

        path = Path(image)

        if not path.exists():
            raise FileNotFoundError(
                f"Image file not found: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Image path is not a file: {path}"
            )

        suffix = path.suffix.lower()

        if suffix not in cls.SUPPORTED_IMAGE_TYPES:
            raise ValueError(
                f"Unsupported image type: {suffix}"
            )

        data = path.read_bytes()

        if not data:
            raise ValueError(
                "The uploaded image is empty."
            )

        mime_type, _ = mimetypes.guess_type(
            path.name
        )

        if not mime_type:
            raise ValueError(
                f"Unable to determine image MIME type: "
                f"{path.name}"
            )

        if mime_type not in cls.SUPPORTED_IMAGE_MIME_TYPES:
            raise ValueError(
                f"Unsupported image MIME type: {mime_type}"
            )

        return data, mime_type

    # ======================================================
    # Prompt
    # ======================================================

    @staticmethod
    def _build_prompt(
        prompt: str | None,
    ) -> str:

        user_instruction = (
            prompt.strip()
            if prompt and prompt.strip()
            else (
                "Analyze this image and explain the "
                "useful information it contains."
            )
        )

        return f"""
You are analyzing a user-uploaded image.

User request:
{user_instruction}

Instructions:

1. Inspect the actual image carefully.

2. Answer the user's request directly.

3. Use only information supported by the image.

4. Do not invent values, labels, text, objects,
   errors, code, or conclusions that are not supported
   by the image.

5. If readable text is visible, extract important text
   accurately.

6. If the image contains a chart, table, diagram,
   architecture, workflow, UI, screenshot, or code,
   explain its relevant structure and information.

7. If the image contains an error message:
   - identify the visible error,
   - explain what it means,
   - provide troubleshooting suggestions,
   - clearly separate visible facts from recommendations.

8. If the user asks for key points, provide concise
   bullet points.

9. If the user asks to extract data, preserve the
   visible values and labels as accurately as possible.

10. If the image does not contain useful information,
    clearly state that.

11. Never claim that you saw information that is not
    actually visible in the image.
""".strip()

    # ======================================================
    # Data URL
    # ======================================================

    @staticmethod
    def _data_url(
        data: bytes,
        mime_type: str,
    ) -> str:

        encoded = base64.b64encode(
            data
        ).decode("utf-8")

        return (
            f"data:{mime_type};base64,{encoded}"
        )

    # ======================================================
    # Analyze
    # ======================================================

    async def analyze(
        self,
        image: str | Path | bytes,
        *,
        prompt: str | None = None,
        **kwargs: Any,
    ) -> VisionResult:

        try:

            logger.info(
                "Groq vision analysis started | "
                "model=%s",
                self._model,
            )

            # --------------------------------------------------
            # Read image
            # --------------------------------------------------

            data, mime_type = self._read_image(
                image
            )

            logger.info(
                "Vision image loaded | "
                "mime_type=%s | size=%d bytes",
                mime_type,
                len(data),
            )

            # --------------------------------------------------
            # Client
            # --------------------------------------------------

            client = self._get_client()

            # --------------------------------------------------
            # Generation settings
            # --------------------------------------------------

            temperature = float(
                kwargs.get(
                    "temperature",
                    settings.ai.TEMPERATURE,
                )
            )

            max_tokens = int(
                kwargs.get(
                    "max_tokens",
                    settings.ai.MAX_TOKENS,
                )
            )

            # --------------------------------------------------
            # Groq Vision
            # --------------------------------------------------

            completion = (
                await client.chat.completions.create(
                    model=self._model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": (
                                        self._build_prompt(
                                            prompt
                                        )
                                    ),
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": (
                                            self._data_url(
                                                data,
                                                mime_type,
                                            )
                                        )
                                    },
                                },
                            ],
                        }
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=False,
                )
            )

            # --------------------------------------------------
            # Response
            # --------------------------------------------------

            if not completion.choices:

                logger.warning(
                    "Groq vision returned no choices."
                )

                return VisionResult.no_content(
                    "The vision model returned no result.",
                    provider=self.provider_name,
                    model=self._model,
                )

            content = (
                completion
                .choices[0]
                .message
                .content
                or ""
            ).strip()

            if not content:

                logger.warning(
                    "Groq vision returned empty content."
                )

                return VisionResult.no_content(
                    (
                        "The vision model did not return "
                        "useful image content."
                    ),
                    provider=self.provider_name,
                    model=self._model,
                )

            logger.info(
                "Groq vision analysis completed | "
                "model=%s | characters=%d",
                self._model,
                len(content),
            )

            return VisionResult.success_result(
                content=content,
                confidence=1.0,
                image_type="image",
                provider=self.provider_name,
                model=self._model,
                mime_type=mime_type,
            )

        except Exception as exc:

            logger.exception(
                "Groq vision analysis failed | "
                "model=%s | error=%s",
                self._model,
                exc,
            )

            return VisionResult.failure(
                message=str(exc),
                provider=self.provider_name,
                model=self._model,
            )

    # ======================================================
    # Supported File
    # ======================================================

    def is_supported(
        self,
        file_path: str | Path,
    ) -> bool:

        suffix = Path(
            file_path
        ).suffix.lower()

        return (
            suffix
            in self.SUPPORTED_IMAGE_TYPES
        )