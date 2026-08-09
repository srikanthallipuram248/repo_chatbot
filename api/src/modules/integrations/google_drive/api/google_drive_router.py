"""
Google Drive Router

Handles:

- Google OAuth login
- OAuth callback
- Connected Google Drive accounts
- Drive file browsing
- Drive file search
- File metadata
- Default account
- Account disconnect
- Drive file import
- Background document processing
"""

from __future__ import annotations

import secrets
from datetime import datetime, timedelta

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Query,
    status,
)
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from src.common.responses import ApiResponse
from src.core.database import get_db
from src.core.logging import get_logger

from src.modules.authentication.dependencies import (
    get_current_active_user,
    get_current_user,
)

from src.modules.documents.services.document_processor import (
    DocumentProcessor,
)

from src.modules.integrations.google_drive.models.google_oauth_state_model import (
    GoogleOAuthState
)
from src.modules.integrations.google_drive.repositories.google_drive_account_repository import (
    GoogleDriveAccountRepository,
)

from src.modules.integrations.google_drive.repositories.google_oauth_state_repository import (
    GoogleOAuthStateRepository,
)

from src.modules.integrations.google_drive.schemas.google_drive_response import (
    GoogleDriveAccountResponse,
    GoogleDriveFileListResponse,
    GoogleDriveFileResponse,
)

from src.modules.integrations.google_drive.schemas.import_files_request import (
    ImportFilesRequest,
)

from src.modules.integrations.google_drive.schemas.import_files_response import (
    ImportFilesResponse,
    ImportedDocument,
)

from src.modules.integrations.google_drive.services.google_drive_auth_service import (
    GoogleDriveAuthService,
)

from src.modules.integrations.google_drive.services.google_drive_service import (
    GoogleDriveService,
)

from src.modules.integrations.google_drive.services.google_drive_sync_service import (
    GoogleDriveSyncService,
)

from src.modules.users.models.user_model import User


logger = get_logger(__name__)


router = APIRouter(
    prefix="/google-drive",
    tags=["Google Drive"],
)


# ==========================================================
# Helpers
# ==========================================================


def _get_user_drive_account(
    *,
    db: Session,
    user_id: int,
    account_id: int,
):
    """
    Verify that a Google Drive account belongs to the
    currently authenticated user.
    """

    repository = GoogleDriveAccountRepository(db)

    account = repository.get_user_account(
        user_id=user_id,
        account_id=account_id,
    )

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Google Drive account not found.",
        )

    if not account.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Google Drive account is inactive.",
        )

    return account


# ==========================================================
# Connect Google Account
# ==========================================================


@router.get(
    "/login",
    response_model=ApiResponse[str],
)
def login(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_active_user,
    ),
):
    """
    Generate Google OAuth authorization URL.

    A short-lived random state is stored in the database
    and linked to the authenticated user.
    """

    auth_service = GoogleDriveAuthService(db)

    try:

        state = secrets.token_urlsafe(32)

        oauth_state = GoogleOAuthState(
            state=state,
            user_id=current_user.id,
            expires_at=(
                datetime.utcnow()
                + timedelta(minutes=10)
            ),
        )

        GoogleOAuthStateRepository(
            db
        ).create(oauth_state)

        authorization_url = (
            auth_service.get_authorization_url(
                state
            )
        )

        return ApiResponse(
            success=True,
            message=(
                "Google authorization URL "
                "generated successfully."
            ),
            data=authorization_url,
        )

    finally:

        auth_service.close()


# ==========================================================
# OAuth Callback
# ==========================================================


@router.get(
    "/callback",
)
def callback(
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db),
):
    """
    Google OAuth callback.

    The OAuth state determines which authenticated
    application user owns the newly connected account.
    """

    auth_service = GoogleDriveAuthService(db)
    oauth_repository = GoogleOAuthStateRepository(db)

    try:

        # --------------------------------------------------
        # Validate OAuth state
        # --------------------------------------------------

        oauth_state = (
            oauth_repository.get_by_state(
                state
            )
        )

        if oauth_state is None:

            logger.warning(
                "Invalid Google OAuth state."
            )

            return RedirectResponse(
                url=(
                    "http://localhost:5173/"
                    "connections/google-drive"
                    "?status=invalid_state"
                ),
                status_code=302,
            )

        # --------------------------------------------------
        # Check state expiration
        # --------------------------------------------------

        if (
            oauth_state.expires_at
            < datetime.utcnow()
        ):

            oauth_repository.delete(
                oauth_state
            )

            logger.warning(
                "Expired Google OAuth state."
            )

            return RedirectResponse(
                url=(
                    "http://localhost:5173/"
                    "connections/google-drive"
                    "?status=expired"
                ),
                status_code=302,
            )

        # --------------------------------------------------
        # Exchange OAuth code
        # --------------------------------------------------

        auth_service.connect_account(
            user_id=oauth_state.user_id,
            authorization_code=code,
        )

        # --------------------------------------------------
        # OAuth state is one-time use
        # --------------------------------------------------

        oauth_repository.delete(
            oauth_state
        )

        logger.info(
            "Google Drive OAuth connection completed | "
            "user=%s",
            oauth_state.user_id,
        )

        return RedirectResponse(
            url=(
                "http://localhost:5173/"
                "connections/google-drive"
                "?status=success"
            ),
            status_code=302,
        )

    except Exception:

        logger.exception(
            "Google Drive OAuth callback failed."
        )

        return RedirectResponse(
            url=(
                "http://localhost:5173/"
                "connections/google-drive"
                "?status=error"
            ),
            status_code=302,
        )

    finally:

        auth_service.close()


# ==========================================================
# Connected Accounts
# ==========================================================


@router.get(
    "/accounts",
    response_model=ApiResponse[
        list[GoogleDriveAccountResponse]
    ],
)
def accounts(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_active_user,
    ),
):
    """
    Return Google Drive accounts belonging to
    the authenticated user.
    """

    repository = GoogleDriveAccountRepository(
        db
    )

    accounts = (
        repository.get_user_accounts(
            current_user.id
        )
    )

    return ApiResponse(
        success=True,
        data=[
            GoogleDriveAccountResponse.model_validate(
                account
            )
            for account in accounts
        ],
    )


# ==========================================================
# List Files
# ==========================================================


@router.get(
    "/files",
    response_model=ApiResponse[
        GoogleDriveFileListResponse
    ],
)
def list_files(
    account_id: int,
    folder_id: str = "root",
    page_size: int = 100,
    page_token: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_active_user,
    ),
):
    """
    List files from a user's Google Drive account.
    """

    # ------------------------------------------------------
    # Security: verify ownership
    # ------------------------------------------------------

    _get_user_drive_account(
        db=db,
        user_id=current_user.id,
        account_id=account_id,
    )

    # ------------------------------------------------------
    # Drive API
    # ------------------------------------------------------

    auth_service = GoogleDriveAuthService(db)
    drive_service = GoogleDriveService(
        auth_service
    )

    try:

        result = drive_service.list_files(
            account_id=account_id,
            folder_id=folder_id,
            page_size=min(
                max(page_size, 1),
                1000,
            ),
            page_token=page_token,
        )

    finally:

        drive_service.close()
        auth_service.close()

    # ------------------------------------------------------
    # Convert API response
    # ------------------------------------------------------

    files = []

    for item in result.get(
        "files",
        [],
    ):

        mime_type = item.get(
            "mimeType",
            "",
        )

        files.append(
            GoogleDriveFileResponse(
                id=item["id"],
                name=item["name"],
                mime_type=mime_type,
                size=(
                    int(item["size"])
                    if item.get("size")
                    else None
                ),
                modified_time=item.get(
                    "modifiedTime"
                ),
                web_view_link=item.get(
                    "webViewLink"
                ),
                icon_link=item.get(
                    "iconLink"
                ),
                thumbnail_link=item.get(
                    "thumbnailLink"
                ),
                is_folder=(
                    mime_type
                    == (
                        "application/"
                        "vnd.google-apps.folder"
                    )
                ),
            )
        )

    return ApiResponse(
        success=True,
        data=GoogleDriveFileListResponse(
            files=files,
            next_page_token=result.get(
                "nextPageToken"
            ),
        ),
    )


# ==========================================================
# Search Files
# ==========================================================


@router.get(
    "/search",
    response_model=ApiResponse[
        GoogleDriveFileListResponse
    ],
)
def search_files(
    account_id: int,
    keyword: str,
    page_size: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_active_user,
    ),
):
    """
    Search files inside the authenticated user's
    Google Drive account.
    """

    keyword = keyword.strip()

    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search keyword cannot be empty.",
        )

    _get_user_drive_account(
        db=db,
        user_id=current_user.id,
        account_id=account_id,
    )

    auth_service = GoogleDriveAuthService(db)
    drive_service = GoogleDriveService(
        auth_service
    )

    try:

        result = drive_service.search_files(
            account_id=account_id,
            keyword=keyword,
            page_size=min(
                max(page_size, 1),
                1000,
            ),
        )

    finally:

        drive_service.close()
        auth_service.close()

    files = []

    for item in result.get(
        "files",
        [],
    ):

        mime_type = item.get(
            "mimeType",
            "",
        )

        files.append(
            GoogleDriveFileResponse(
                id=item["id"],
                name=item["name"],
                mime_type=mime_type,
                size=(
                    int(item["size"])
                    if item.get("size")
                    else None
                ),
                modified_time=item.get(
                    "modifiedTime"
                ),
                web_view_link=item.get(
                    "webViewLink"
                ),
                icon_link=item.get(
                    "iconLink"
                ),
                thumbnail_link=item.get(
                    "thumbnailLink"
                ),
                is_folder=(
                    mime_type
                    == (
                        "application/"
                        "vnd.google-apps.folder"
                    )
                ),
            )
        )

    return ApiResponse(
        success=True,
        data=GoogleDriveFileListResponse(
            files=files,
            next_page_token=result.get(
                "nextPageToken"
            ),
        ),
    )


# ==========================================================
# File Metadata
# ==========================================================


@router.get(
    "/files/{file_id}",
    response_model=ApiResponse[
        GoogleDriveFileResponse
    ],
)
def get_file(
    file_id: str,
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_active_user,
    ),
):
    """
    Get metadata for a Google Drive file.
    """

    _get_user_drive_account(
        db=db,
        user_id=current_user.id,
        account_id=account_id,
    )

    auth_service = GoogleDriveAuthService(db)
    drive_service = GoogleDriveService(
        auth_service
    )

    try:

        file = drive_service.get_file(
            account_id=account_id,
            file_id=file_id,
        )

    finally:

        drive_service.close()
        auth_service.close()

    mime_type = file.get(
        "mimeType",
        "",
    )

    response = GoogleDriveFileResponse(
        id=file["id"],
        name=file["name"],
        mime_type=mime_type,
        size=(
            int(file["size"])
            if file.get("size")
            else None
        ),
        modified_time=file.get(
            "modifiedTime"
        ),
        web_view_link=file.get(
            "webViewLink"
        ),
        icon_link=file.get(
            "iconLink"
        ),
        thumbnail_link=file.get(
            "thumbnailLink"
        ),
        is_folder=(
            mime_type
            == (
                "application/"
                "vnd.google-apps.folder"
            )
        ),
    )

    return ApiResponse(
        success=True,
        data=response,
    )


# ==========================================================
# Set Default Account
# ==========================================================


@router.patch(
    "/accounts/{account_id}/default",
    response_model=ApiResponse[None],
)
def set_default_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_active_user,
    ),
):
    """
    Set a user's Google Drive account as default.
    """

    _get_user_drive_account(
        db=db,
        user_id=current_user.id,
        account_id=account_id,
    )

    auth_service = GoogleDriveAuthService(
        db
    )

    try:

        auth_service.set_default_account(
            user_id=current_user.id,
            account_id=account_id,
        )

    finally:

        auth_service.close()

    return ApiResponse(
        success=True,
        message=(
            "Default Google Drive account "
            "updated."
        ),
    )


# ==========================================================
# Disconnect Account
# ==========================================================


@router.delete(
    "/accounts/{account_id}",
    response_model=ApiResponse[None],
)
def disconnect_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_active_user,
    ),
):
    """
    Disconnect the authenticated user's
    Google Drive account.
    """

    _get_user_drive_account(
        db=db,
        user_id=current_user.id,
        account_id=account_id,
    )

    auth_service = GoogleDriveAuthService(
        db
    )

    try:

        auth_service.disconnect_account(
            user_id=current_user.id,
            account_id=account_id,
        )

    finally:

        auth_service.close()

    return ApiResponse(
        success=True,
        message=(
            "Google Drive account "
            "disconnected."
        ),
    )


# ==========================================================
# Import Google Drive Files
# ==========================================================


@router.post(
    "/import",
    response_model=ImportFilesResponse,
)
async def import_google_drive_files(
    request: ImportFilesRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user,
    ),
):
    """
    Import selected Google Drive files.

    Flow
    ----
    Google Drive
        ↓
    Download / Export
        ↓
    Local Storage
        ↓
    Document record
        ↓
    Background DocumentProcessor
        ↓
    Extraction
        ↓
    Chunking
        ↓
    Embeddings
        ↓
    Qdrant
    """

    # ------------------------------------------------------
    # Validate request
    # ------------------------------------------------------

    if not request.file_ids:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "At least one Google Drive "
                "file must be selected."
            ),
        )

    # ------------------------------------------------------
    # Validate account ownership
    # ------------------------------------------------------

    _get_user_drive_account(
        db=db,
        user_id=current_user.id,
        account_id=request.account_id,
    )

    # ------------------------------------------------------
    # Import selected files
    # ------------------------------------------------------

    sync_service = (
        GoogleDriveSyncService(db)
    )

    result = (
        await sync_service.import_files(
            user_id=current_user.id,
            account_id=request.account_id,
            file_ids=request.file_ids,
            force_upload=request.force_upload,
        )
    )

    # ------------------------------------------------------
    # Extract imported documents
    # ------------------------------------------------------

    documents = result.get(
        "documents",
        [],
    )

    imported = result.get(
        "imported",
        [],
    )

    skipped = result.get(
        "skipped",
        [],
    )

    failed = result.get(
        "failed",
        [],
    )

    # ------------------------------------------------------
    # Start document processing
    # ------------------------------------------------------

    processor = DocumentProcessor(db)

    for document in documents:

        background_tasks.add_task(
            processor.process_document,
            document.id,
        )

    # ------------------------------------------------------
    # Build response
    # ------------------------------------------------------

    imported_documents = [
        ImportedDocument(
            id=document.id,
            title=document.title,
            processing_status=(
                document.processing_status
            ),
        )
        for document in documents
    ]

    # ------------------------------------------------------
    # Dynamic message
    # ------------------------------------------------------

    total_requested = len(
        request.file_ids
    )

    imported_count = len(
        imported_documents
    )

    skipped_count = len(
        skipped
    )

    failed_count = len(
        failed
    )

    if failed_count == 0 and skipped_count == 0:

        message = (
            f"{imported_count} file"
            f"{'s' if imported_count != 1 else ''} "
            "imported successfully."
        )

    elif imported_count > 0:

        message = (
            f"{imported_count} of "
            f"{total_requested} selected files "
            "imported successfully."
        )

    else:

        message = (
            "No files were imported."
        )

    logger.info(
        "Google Drive import request completed | "
        "user=%s account=%s requested=%d "
        "imported=%d skipped=%d failed=%d",
        current_user.id,
        request.account_id,
        total_requested,
        imported_count,
        skipped_count,
        failed_count,
    )

    # ------------------------------------------------------
    # Existing response schema compatibility
    # ------------------------------------------------------

    return ImportFilesResponse(
        message=message,
        documents=imported_documents,
    )