from pydantic import BaseModel


class StoredFileInfo(BaseModel):
    original_file_name: str
    stored_file_name: str
    file_path: str
    file_extension: str
    mime_type: str | None
    file_size: int
    file_hash: str