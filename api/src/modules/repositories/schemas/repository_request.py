from uuid import UUID

from pydantic import BaseModel
from pydantic import HttpUrl


class RepositoryRequest(BaseModel):
    """
    Request model for creating a repository.
    """

    source_url: HttpUrl

    conversation_id: UUID