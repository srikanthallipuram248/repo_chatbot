"""
Google Drive integration constants.
"""

# ==========================================================
# OAuth
# ==========================================================

GOOGLE_OAUTH_BASE_URL = "https://accounts.google.com/o/oauth2/auth"

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"

GOOGLE_USER_INFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"

# ==========================================================
# Google Drive API
# ==========================================================

GOOGLE_DRIVE_API = "https://www.googleapis.com/drive/v3"

GOOGLE_DRIVE_DOWNLOAD = (
    "https://www.googleapis.com/drive/v3/files/{file_id}"
)

# ==========================================================
# OAuth Parameters
# ==========================================================

ACCESS_TYPE = "offline"

PROMPT = "consent"

RESPONSE_TYPE = "code"

# ==========================================================
# Google Workspace MIME Types
# ==========================================================

GOOGLE_DOC = "application/vnd.google-apps.document"

GOOGLE_SHEET = "application/vnd.google-apps.spreadsheet"

GOOGLE_SLIDE = "application/vnd.google-apps.presentation"

GOOGLE_DRAWING = "application/vnd.google-apps.drawing"

GOOGLE_FORM = "application/vnd.google-apps.form"

GOOGLE_SCRIPT = "application/vnd.google-apps.script"

GOOGLE_FOLDER = "application/vnd.google-apps.folder"

# ==========================================================
# Export MIME Types
# ==========================================================

GOOGLE_EXPORT_TYPES = {
    GOOGLE_DOC: "text/plain",
    GOOGLE_SHEET: "text/csv",
    GOOGLE_SLIDE: "application/pdf",
    GOOGLE_DRAWING: "image/png",
}