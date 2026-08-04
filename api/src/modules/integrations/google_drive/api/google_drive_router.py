"""
Google Drive Router
"""
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    Query,
)
from fastapi import HTTPException
from sqlalchemy.orm import Session

from src.common.responses import ApiResponse
from src.core.database import get_db

from src.modules.authentication.dependencies import (
    get_current_active_user,
)
from fastapi.responses import RedirectResponse
from src.modules.users.models.user_model import User

from src.modules.integrations.google_drive.services.google_drive_auth_service import (
    GoogleDriveAuthService,
)

from src.modules.integrations.google_drive.services.google_drive_service import (
    GoogleDriveService,
)

from src.modules.integrations.google_drive.schemas.google_drive_response import (
    GoogleDriveAccountResponse,
    GoogleDriveFileListResponse,
    GoogleDriveFileResponse,
)

from src.modules.documents.services.document_processor import (
    DocumentProcessor,
)

from src.modules.integrations.google_drive.schemas.import_files_request import (
    ImportFilesRequest,
)

from src.modules.integrations.google_drive.schemas.import_files_response import (
    ImportFilesResponse,
    ImportedDocument,
)

from src.modules.integrations.google_drive.services.google_drive_sync_service import (
    GoogleDriveSyncService,
)

from src.modules.authentication.dependencies import (
    get_current_user
)

from src.modules.users.models.user_model import User

from datetime import datetime, timedelta
import secrets

from src.modules.integrations.google_drive.models.google_oauth_state_model import (
    GoogleOAuthState,
)
from src.modules.integrations.google_drive.repositories.google_oauth_state_repository import (
    GoogleOAuthStateRepository,
)




router = APIRouter(
    prefix="/google-drive",
    tags=["Google Drive"],
)


# ==========================================================
# Connect Google Account
# ==========================================================

@router.get(
    "/login",
    response_model=ApiResponse[str],
)
def login(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Generate Google OAuth authorization URL.
    """

    auth_service = GoogleDriveAuthService(db)

    # Generate CSRF protection state
    state = secrets.token_urlsafe(32)

    oauth_state = GoogleOAuthState(
        state=state,
        user_id=current_user.id,
        expires_at=datetime.utcnow() + timedelta(minutes=10),
    )

    GoogleOAuthStateRepository(db).create(oauth_state)

    authorization_url = auth_service.get_authorization_url(state)

    return ApiResponse(
        success=True,
        message="Google authorization URL generated successfully.",
        data=authorization_url,
    )


# ==========================================================
# OAuth Callback
# ==========================================================

@router.get("/callback")
def callback(
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db),
):
    """
    Google OAuth callback.
    """

    auth_service = GoogleDriveAuthService(db)
    oauth_repository = GoogleOAuthStateRepository(db)

    try:

        # Find OAuth state
        oauth_state = oauth_repository.get_by_state(state)

        if oauth_state is None:
            return RedirectResponse(
                url="http://localhost:5173/connections/google-drive?status=invalid_state",
                status_code=302,
            )

        # Check expiration
        if oauth_state.expires_at < datetime.utcnow():
            oauth_repository.delete(oauth_state)

            return RedirectResponse(
                url="http://localhost:5173/connections/google-drive?status=expired",
                status_code=302,
            )

        # Connect Google account
        auth_service.connect_account(
            user_id=oauth_state.user_id,
            authorization_code=code,
        )

        # Remove temporary OAuth state
        oauth_repository.delete(oauth_state)

        # Redirect with success
        return RedirectResponse(
            url="http://localhost:5173/connections/google-drive?status=success",
            status_code=302,
        )

    except Exception as e:

        print(e)

        return RedirectResponse(
            url="http://localhost:5173/connections/google-drive?status=error",
            status_code=302,
        )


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
    current_user: User = Depends(get_current_active_user),
):
    """
    List connected Google accounts.
    """

    auth_service = GoogleDriveAuthService(db)

    accounts = auth_service.repository.get_user_accounts(
        current_user.id
    )

    return ApiResponse(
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
    response_model=ApiResponse[GoogleDriveFileListResponse],
)
def list_files(
    account_id: int,
    folder_id: str = "root",
    page_size: int = 100,
    page_token: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    List Google Drive files.
    """

    auth_service = GoogleDriveAuthService(db)
    drive_service = GoogleDriveService(auth_service)

    result = drive_service.list_files(
        account_id=account_id,
        folder_id=folder_id,
        page_size=page_size,
        page_token=page_token,
    )

    files = []

    for item in result.get("files", []):

        mime_type = item.get("mimeType", "")

        files.append(
            GoogleDriveFileResponse(
                id=item["id"],
                name=item["name"],
                mime_type=mime_type,
                size=int(item["size"]) if item.get("size") else None,
                modified_time=item.get("modifiedTime"),
                web_view_link=item.get("webViewLink"),
                icon_link=item.get("iconLink"),
                thumbnail_link=item.get("thumbnailLink"),
                is_folder=(
                    mime_type
                    == "application/vnd.google-apps.folder"
                ),
            )
        )

    return ApiResponse(
        data=GoogleDriveFileListResponse(
            files=files,
            next_page_token=result.get("nextPageToken"),
        )
    )


# ==========================================================
# Search Files
# ==========================================================

@router.get(
    "/search",
    response_model=ApiResponse[GoogleDriveFileListResponse],
)
def search_files(
    account_id: int,
    keyword: str,
    page_size: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Search Google Drive files.
    """

    auth_service = GoogleDriveAuthService(db)
    drive_service = GoogleDriveService(auth_service)

    result = drive_service.search_files(
        account_id=account_id,
        keyword=keyword,
        page_size=page_size,
    )

    files = []

    for item in result.get("files", []):

        mime_type = item.get("mimeType", "")

        files.append(
            GoogleDriveFileResponse(
                id=item["id"],
                name=item["name"],
                mime_type=mime_type,
                size=int(item["size"]) if item.get("size") else None,
                modified_time=item.get("modifiedTime"),
                web_view_link=item.get("webViewLink"),
                icon_link=item.get("iconLink"),
                thumbnail_link=item.get("thumbnailLink"),
                is_folder=(
                    mime_type
                    == "application/vnd.google-apps.folder"
                ),
            )
        )

    return ApiResponse(
        data=GoogleDriveFileListResponse(
            files=files,
        )
    )


# ==========================================================
# File Metadata
# ==========================================================

@router.get(
    "/files/{file_id}",
    response_model=ApiResponse[GoogleDriveFileResponse],
)
def get_file(
    file_id: str,
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get Google Drive file metadata.
    """

    auth_service = GoogleDriveAuthService(db)
    drive_service = GoogleDriveService(auth_service)

    file = drive_service.get_file(
        account_id=account_id,
        file_id=file_id,
    )

    mime_type = file.get("mimeType", "")

    response = GoogleDriveFileResponse(
        id=file["id"],
        name=file["name"],
        mime_type=mime_type,
        size=int(file["size"]) if file.get("size") else None,
        modified_time=file.get("modifiedTime"),
        web_view_link=file.get("webViewLink"),
        icon_link=file.get("iconLink"),
        thumbnail_link=file.get("thumbnailLink"),
        is_folder=(
            mime_type
            == "application/vnd.google-apps.folder"
        ),
    )

    return ApiResponse(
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

    auth_service = GoogleDriveAuthService(db)

    auth_service.set_default_account(
        user_id=current_user.id,
        account_id=account_id,
    )

    return ApiResponse(
        success=True,
        message="Default Google Drive account updated.",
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

    auth_service = GoogleDriveAuthService(db)

    auth_service.disconnect_account(
        user_id=current_user.id,
        account_id=account_id,
    )

    return ApiResponse(
        success=True,
        message="Google Drive account disconnected.",
    )

@router.post(
    "/import",
    response_model=ImportFilesResponse,
)
async def import_google_drive_files(
    request: ImportFilesRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sync_service = GoogleDriveSyncService(db)

    documents = await sync_service.import_files(
        user_id=current_user.id,
        account_id=request.account_id,
        file_ids=request.file_ids,
        force_upload=request.force_upload,
    )

    processor = DocumentProcessor(db)

    for document in documents:

        background_tasks.add_task(
            processor.process_document,
            document.id,
        )

    return ImportFilesResponse(
        message="Files imported successfully.",
        documents=[
            ImportedDocument(
                id=document.id,
                title=document.title,
                processing_status=document.processing_status,
            )
            for document in documents
        ],
    )



