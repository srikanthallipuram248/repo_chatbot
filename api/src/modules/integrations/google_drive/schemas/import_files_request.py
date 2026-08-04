from pydantic import BaseModel, Field


class ImportFilesRequest(BaseModel):
    account_id: int = Field(..., gt=0)

    file_ids: list[str] = Field(
        ...,
        min_length=1,
    )

    force_upload: bool = False