from __future__ import annotations

import shutil
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from ai.providers.paddle_ocr_provider import PaddleOCRProvider
from modules.ocr.schemas.ocr_response import OCRResponse
from modules.ocr.services.ocr_service import OCRService

router = APIRouter(
    prefix="/ocr",
    tags=["OCR"],
)

UPLOAD_DIRECTORY = Path("storage/ocr/uploads")
UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)


@router.post(
    "/extract",
    response_model=OCRResponse,
    status_code=status.HTTP_200_OK,
)
async def extract_text(
    file: UploadFile = File(...),
) -> OCRResponse:
    """
    Extract text from an uploaded image.
    """

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is missing.",
        )

    provider = PaddleOCRProvider()

    extension = Path(file.filename).suffix.lower()

    if extension not in {
        ".jpg",
        ".jpeg",
        ".png",
        ".bmp",
        ".tif",
        ".tiff",
        ".webp",
        ".gif",
    }:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format.",
        )

    file_path = UPLOAD_DIRECTORY / file.filename

    try:

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        service = OCRService(provider)

        text = service.extract_text(file_path)

        return OCRResponse(
            provider=provider.provider_name,
            text=text,
            characters=len(text),
            lines=len(text.splitlines()),
            success=True,
        )

    except Exception as ex:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(ex),
        )

    finally:

        if file_path.exists():
            file_path.unlink(missing_ok=True)