from __future__ import annotations

import base64
import mimetypes
import os
from pathlib import Path
from typing import Any

from groq import AsyncGroq

from src.ai.providers.base_vision_provider import (
    BaseVisionProvider,
    VisionResult,
)
from src.core.logging import get_logger

logger = get_logger(__name__)


class GroqVisionProvider(BaseVisionProvider):
    """
    Groq-backed vision provider.

    Configuration:
        GROQ_API_KEY
        GROQ_VISION_MODEL

    GROQ_MODEL is accepted as a fallback.

    The provider is asynchronous so it can be used directly by
    the async chat/image pipeline.
    """

    # Groq vision requests should not receive arbitrarily large
    # uploaded files even if the application's upload limit is higher.
    MAX_IMAGE_SIZE_BYTES = 20 * 1024 * 1024

    SUPPORTED_MIME_TYPES = {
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
        self._api_key = (
            api_key
            or os.getenv("GROQ_API_KEY")
        )

        self._model = (
            model
            or os.getenv("GROQ_VISION_MODEL")
            or os.getenv("GROQ_MODEL")
        )

        self._client: AsyncGroq | None = None

    @property
    def provider_name(self) -> str:
        return "GroqVision"

    # ==========================================================
    # Client
    # ==========================================================

    def _get_client(self) -> AsyncGroq:
        if self._client is not None:
            return self._client

        if not self._api_key:
            raise RuntimeError(
                "GROQ_API_KEY is not configured."
            )

        if not self._model:
            raise RuntimeError(
                "GROQ_VISION_MODEL is not configured. "
                "Set it to a vision-capable Groq model."
            )

        self._client = AsyncGroq(
            api_key=self._api_key,
        )

        logger.info(
            "Groq Vision initialized | model=%s",
            self._model,
        )

        return self._client

    # ==========================================================
    # Image Input
    # ==========================================================

    @classmethod
    def _read_image(
        cls,
        image: str | Path | bytes,
    ) -> tuple[bytes, str]:
        """
        Read and validate image bytes.

        The method accepts:
            - filesystem path
            - pathlib.Path
            - raw bytes
        """

        if isinstance(image, bytes):
            if not image:
                raise ValueError(
                    "The uploaded image is empty."
                )

            if len(image) > cls.MAX_IMAGE_SIZE_BYTES:
                raise ValueError(
                    "The uploaded image is too large for "
                    "visual analysis. Please upload an image "
                    "smaller than 20 MB."
                )

            # Raw bytes have no reliable extension. JPEG is retained
            # as the backward-compatible default used by this API.
            return image, "image/jpeg"

        path = Path(image)

        if not path.exists():
            raise FileNotFoundError(
                f"Image file not found: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Image path is not a file: {path}"
            )

        data = path.read_bytes()

        if not data:
            raise ValueError(
                "The uploaded image is empty."
            )

        if len(data) > cls.MAX_IMAGE_SIZE_BYTES:
            raise ValueError(
                "The uploaded image is too large for "
                "visual analysis. Please upload an image "
                "smaller than 20 MB."
            )

        mime_type, _ = mimetypes.guess_type(
            path.name,
        )

        if not mime_type:
            raise ValueError(
                f"Unable to determine image type: {path.suffix}"
            )

        mime_type = mime_type.lower()

        if mime_type not in cls.SUPPORTED_MIME_TYPES:
            raise ValueError(
                f"Unsupported image type: {mime_type}"
            )

        return data, mime_type

    # ==========================================================
    # Prompt
    # ==========================================================

    @staticmethod
    def _build_prompt(
        prompt: str | None,
    ) -> str:
        user_instruction = (
            prompt.strip()
            if prompt and prompt.strip()
            else (
                "Analyze this image and explain the useful "
                "information it contains."
            )
        )

        return f"""
You are analyzing a user-uploaded image.

User request:
{user_instruction}

Instructions:

1. Inspect the actual image carefully.
2. Use only information supported by the image.
3. Do not invent values, labels, errors, code, or objects
   that are not visible.
4. If readable text is present, preserve important text
   accurately.
5. If the image contains a chart, table, diagram, UI,
   architecture, code screenshot, or error screenshot,
   explain the relevant visible structure and content.
6. If it contains an error message:
   - identify the exact visible error when possible,
   - explain what the visible error means,
   - provide practical troubleshooting steps,
   - clearly separate observed facts from recommendations.
7. If it is a code screenshot, preserve important code,
   filenames, line numbers, commands, and error messages
   that are actually visible.
8. If it is a document/scanned page, extract and summarize
   the visible content accurately.
9. If there is no useful visual content, explicitly say so.
10. Answer the user's request directly.
11. Never claim to have inspected information that is not
    actually visible in the supplied image.
""".strip()

    # ==========================================================
    # Data URL
    # ==========================================================

    @staticmethod
    def _data_url(
        data: bytes,
        mime_type: str,
    ) -> str:
        encoded = base64.b64encode(
            data,
        ).decode("utf-8")

        return (
            f"data:{mime_type};base64,{encoded}"
        )

    # ==========================================================
    # Analyze
    # ==========================================================

    async def analyze(
        self,
        image: str | Path | bytes,
        *,
        prompt: str | None = None,
        **kwargs: Any,
    ) -> VisionResult:
        """
        Analyze a single uploaded image asynchronously.
        """

        try:
            data, mime_type = self._read_image(
                image,
            )

            client = self._get_client()

            temperature = float(
                kwargs.get(
                    "temperature",
                    0.1,
                )
            )

            max_tokens = int(
                kwargs.get(
                    "max_tokens",
                    2048,
                )
            )

            logger.info(
                "Starting Groq vision analysis | "
                "model=%s | mime=%s | size=%d bytes",
                self._model,
                mime_type,
                len(data),
            )

            completion = await client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": self._build_prompt(
                                    prompt,
                                ),
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": self._data_url(
                                        data,
                                        mime_type,
                                    ),
                                },
                            },
                        ],
                    }
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )

            content = ""

            if completion.choices:
                content = (
                    completion.choices[0]
                    .message.content
                    or ""
                ).strip()

            if not content:
                logger.warning(
                    "Groq vision returned no content | model=%s",
                    self._model,
                )

                return VisionResult.no_content(
                    (
                        "The vision model did not return useful "
                        "image content."
                    ),
                    provider=self.provider_name,
                    model=self._model,
                    mime_type=mime_type,
                )

            usage = getattr(
                completion,
                "usage",
                None,
            )

            usage_metadata: dict[str, Any] = {}

            if usage is not None:
                usage_metadata = {
                    "prompt_tokens": getattr(
                        usage,
                        "prompt_tokens",
                        0,
                    ),
                    "completion_tokens": getattr(
                        usage,
                        "completion_tokens",
                        0,
                    ),
                    "total_tokens": getattr(
                        usage,
                        "total_tokens",
                        0,
                    ),
                }

            return VisionResult.success_result(
                content=content,
                confidence=1.0,
                image_type="unknown",
                provider=self.provider_name,
                model=self._model,
                mime_type=mime_type,
                **usage_metadata,
            )

        except Exception as exc:
            logger.exception(
                "Groq vision analysis failed | model=%s | error=%s",
                self._model,
                exc,
            )

            return VisionResult.failure(
                message=str(exc),
                provider=self.provider_name,
                model=self._model,
            )

    # ==========================================================
    # Supported Files
    # ==========================================================

    def is_supported(
        self,
        file_path: str | Path,
    ) -> bool:
        suffix = Path(
            file_path,
        ).suffix.lower()

        return suffix in {
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".bmp",
            ".gif",
            ".tif",
            ".tiff",
        }
