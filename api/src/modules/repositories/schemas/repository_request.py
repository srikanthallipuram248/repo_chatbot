from pydantic import BaseModel, HttpUrl


class RepositoryRequest(BaseModel):
    """
    Request model for creating a repository.
    """

    source_url: HttpUrl