from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.database import get_db

from src.modules.databases.models.database_connection_model import (
    DatabaseConnection,
)

from src.modules.databases.repositories.database_connection_repository import (
    DatabaseConnectionRepository,
)

from src.modules.databases.schemas.database_connection_request import (
    DatabaseConnectionRequest,
)

from src.modules.databases.schemas.database_connection_response import (
    DatabaseConnectionResponse,
)

from src.modules.databases.services.connection_service import (
    connection_service,
)

router = APIRouter(
    prefix="/databases",
    tags=["Databases"],
)

@router.post(
    "/connections",
    response_model=DatabaseConnectionResponse,
)
def create_connection(
    request: DatabaseConnectionRequest,
    db: Session = Depends(get_db),
):

    repository = DatabaseConnectionRepository(db)

    connection = DatabaseConnection(
        user_id=1,  # TODO: Replace with authenticated user

        connection_name=request.connection_name,

        database_type=request.database_type,

        host=request.host,

        port=request.port,

        database_name=request.database_name,

        username=request.username,

        password=request.password,

        schema_name=request.schema_name,

        is_default=request.is_default,
    )

    repository.create(connection)

    connection_service.create_connection(
        connection_id=str(connection.id),
        database_type=request.database_type,
        host=request.host,
        port=request.port,
        database=request.database_name,
        username=request.username,
        password=request.password,
    )

    return DatabaseConnectionResponse(
        id=connection.id,
        connection_name=connection.connection_name,
        database_type=connection.database_type.value,
        host=connection.host,
        port=connection.port,
        database_name=connection.database_name,
        schema_name=connection.schema_name,
        is_default=connection.is_default,
        status=connection.status.value,
        connected=True,
        message="Connection created successfully.",
        last_connected_at=connection.last_connected_at,
        created_at=connection.created_at,
        updated_at=connection.updated_at,
    )
@router.get(
    "/connections",
    response_model=list[DatabaseConnectionResponse],
)
def list_connections(
    db: Session = Depends(get_db),
):

    repository = DatabaseConnectionRepository(db)

    connections = repository.list_connections(
        user_id=1,
    )

    return [
        DatabaseConnectionResponse(
            id=c.id,
            connection_name=c.connection_name,
            database_type=c.database_type.value,
            host=c.host,
            port=c.port,
            database_name=c.database_name,
            schema_name=c.schema_name,
            is_default=c.is_default,
            status=c.status.value,
            connected=False,
            message="",
            last_connected_at=c.last_connected_at,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )
        for c in connections
    ]
@router.get(
    "/connections/{connection_id}",
    response_model=DatabaseConnectionResponse,
)
def get_connection(
    connection_id: UUID,
    db: Session = Depends(get_db),
):

    repository = DatabaseConnectionRepository(db)

    connection = repository.get_by_id(
        connection_id,
    )

    if connection is None:
        raise ValueError("Connection not found.")

    return DatabaseConnectionResponse(
        id=connection.id,
        connection_name=connection.connection_name,
        database_type=connection.database_type.value,
        host=connection.host,
        port=connection.port,
        database_name=connection.database_name,
        schema_name=connection.schema_name,
        is_default=connection.is_default,
        status=connection.status.value,
        connected=False,
        message="",
        last_connected_at=connection.last_connected_at,
        created_at=connection.created_at,
        updated_at=connection.updated_at,
    )
@router.delete(
    "/connections/{connection_id}",
)
def delete_connection(
    connection_id: UUID,
    db: Session = Depends(get_db),
):

    repository = DatabaseConnectionRepository(db)

    connection = repository.get_by_id(
        connection_id,
    )

    if connection is None:
        raise ValueError("Connection not found.")

    connection_service.remove_connection(
        str(connection.id),
    )

    repository.delete(connection)

    return {
        "message": "Connection deleted successfully."
    }

@router.post(
    "/connections/{connection_id}/test",
)
def test_connection(
    connection_id: UUID,
    db: Session = Depends(get_db),
):

    connector = connection_service.load_connection(
        db=db,
        connection_id=connection_id,
    )

    return {
        "connected": connector.test_connection(),
    }

