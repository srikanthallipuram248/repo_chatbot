import time
from pathlib import Path
from typing import Any, Optional

from qdrant_client import QdrantClient

from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchAny,
    MatchValue,
    PointStruct,
    VectorParams,
)

from src.core.config import settings

from src.core.logging import get_logger

logger = get_logger(__name__)

DOCUMENT_ID = "document_id"
WORKSPACE_ID = "workspace_id"
UPLOADED_BY = "uploaded_by"
REPOSITORY_ID = "repository_id"
KNOWLEDGE_TYPE = "knowledge_type"
FILE_TYPE = "file_type"
EXTENSION = "extension"
DRIVE_FILE_ID = "drive_file_id"


class QdrantService:

    _client: QdrantClient | None = None
    _collection_initialized = False

    """
    Enterprise Qdrant Service

    Responsibilities
    ----------------
    • Collection management
    • Vector insertion
    • Bulk insertion
    • Hybrid vector search
    • Metadata filtering
    • Document deletion
    """
    

    def __init__(self):
        
        self.collection_name = settings.qdrant.QDRANT_COLLECTION

        print("\n******** USING QDRANT SERVICE ********")
        print(__file__)
        print("Collection:", self.collection_name)
        print("*************************************\n")

        self.embedding_dimension = (
            settings.qdrant.EMBEDDING_DIMENSION
        )

        self.default_score_threshold = getattr(
            settings.qdrant,
            "SEARCH_SCORE_THRESHOLD",
            0.4,
        )

        storage_path = Path(
            settings.qdrant.QDRANT_STORAGE_PATH
        )

        storage_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        if QdrantService._client is None:

            QdrantService._client = QdrantClient(
                path=str(storage_path),
            )

        self.client = QdrantService._client

        logger.debug(
            "Qdrant client initialized."
        )

        if not QdrantService._collection_initialized:

            self.create_collection()

            QdrantService._collection_initialized = True

    # ==========================================================
    # Collection Management
    # ==========================================================

    def create_collection(self) -> None:

        collections = self.client.get_collections()

        collection_names = [
            collection.name
            for collection in collections.collections
        ]

        if self.collection_name in collection_names:

            info = self.client.get_collection(
                self.collection_name
            )

            vectors = info.config.params.vectors

            if vectors is None:
                current_dimension = None
            else:
                current_dimension = vectors.size

            if current_dimension == self.embedding_dimension:
                return

            logger.warning(
                "Embedding dimension changed. "
                "Recreating collection '%s'.",
                self.collection_name,
            )

            self.client.delete_collection(
                self.collection_name
            )

        logger.info(
            "Creating Qdrant collection '%s'.",
            self.collection_name,
        )

        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=self.embedding_dimension,
                distance=Distance.COSINE,
            ),
        )
        
        self._create_payload_index(DOCUMENT_ID, "integer")
        self._create_payload_index(WORKSPACE_ID, "integer")
        self._create_payload_index(UPLOADED_BY, "integer")
        self._create_payload_index(REPOSITORY_ID, "keyword")
        self._create_payload_index(KNOWLEDGE_TYPE, "keyword")
        self._create_payload_index(FILE_TYPE, "keyword")
        self._create_payload_index(EXTENSION, "keyword")
        self._create_payload_index(DRIVE_FILE_ID, "keyword")

    def _create_payload_index(
        self,
        field_name: str,
        field_schema: str,
    ) -> None:
        """
        Create a payload index if it doesn't already exist.
        """

        try:

            self.client.create_payload_index(
                collection_name=self.collection_name,
                field_name=field_name,
                field_schema=field_schema,
            )

        except Exception:

            logger.debug(
                "Payload index already exists: %s",
                field_name,
            )

    def recreate_collection(self) -> None:

        logger.warning(
            "Recreating Qdrant collection '%s'.",
            self.collection_name,
        )

        self.client.delete_collection(
            self.collection_name
        )

        QdrantService._collection_initialized = False

        self.create_collection()

        QdrantService._collection_initialized = True

    # ==========================================================
    # Health
    # ==========================================================

    def health_check(self) -> bool:

        try:

            self.client.get_collections()

            logger.debug(
                "Qdrant health check passed."
            )

            return True

        except Exception as exc:

            logger.exception(
                "Qdrant health check failed: %s",
                exc,
            )

            return False

    # ==========================================================
    # Insert One
    # ==========================================================

    def upsert_chunk(
        self,
        *,
        chunk_id: int,
        embedding: list[float],
        payload: dict[str, Any],
    ) -> None:

        if len(embedding) != self.embedding_dimension:
            raise ValueError(
                f"Invalid embedding dimension. "
                f"Expected {self.embedding_dimension}, "
                f"got {len(embedding)}."
            )
        
        try:

            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=str(chunk_id),
                        vector=embedding,
                        payload=payload,
                    )
                ],
            )

        except Exception:

            logger.exception(
                "Failed to insert vectors into Qdrant."
            )

            raise

    # ==========================================================
    # Bulk Insert
    # ==========================================================

    def upsert_chunks(
        self,
        chunks: list[dict[str, Any]],
        batch_size: int = 1000,
    ) -> int:

        if not chunks:
            return 0
        
        points: list[PointStruct] = []

        for chunk in chunks:

            embedding = chunk["embedding"]

            if len(embedding) != self.embedding_dimension:
                raise ValueError(
                    f"Invalid embedding dimension. "
                    f"Expected {self.embedding_dimension}, "
                    f"got {len(embedding)}."
                )

            point_id = str(chunk["chunk_id"])

            print("\n========== QDRANT POINT ==========")
            print("Point ID :", point_id)
            print("Type     :", type(chunk["chunk_id"]))
            print("=================================\n")

            points.append(
                PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload=chunk["payload"],
                )
            )

        for start in range(
            0,
            len(points),
            batch_size,
        ):

            self.client.upsert(
                collection_name=self.collection_name,
                points=points[start : start + batch_size],
            )
            
            print("\n========== UPSERT ==========")
            print("Batch Size :", len(points[start : start + batch_size]))

            sample = points[start].payload

            print("Repository :", sample.get("repository_id"))
            print("Knowledge  :", sample.get("knowledge_type"))
            print("Filename   :", sample.get("filename"))

            count = self.client.count(
                collection_name=self.collection_name,
                exact=True,
            ).count

            print("Total Qdrant Points :", count)
            print("================================\n")
            
            count = self.client.count(
                collection_name=self.collection_name,
                exact=True,
            ).count

            print("Qdrant count after upsert:", count)

            logger.info(
                "Inserted %d vectors into Qdrant.",
                len(
                    points[start : start + batch_size]
                ),
            )
        return len(points)

    # ==========================================================
    # Search
    # ==========================================================

    def search_vectors(
        self,
        *,
        embedding: list[float],
        limit: int = 50,
        score_threshold: Optional[float] = None,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[dict[str, Any]]:
        
        if len(embedding) != self.embedding_dimension:
            raise ValueError(
                f"Invalid embedding dimension. "
                f"Expected {self.embedding_dimension}, "
                f"got {len(embedding)}."
            )

        threshold = (
            score_threshold
            if score_threshold is not None
            else self.default_score_threshold
        )
        
        print("\n========== QDRANT DEBUG ==========")
        print("Client Type:", type(self.client))
        print("Has query_points:", hasattr(self.client, "query_points"))
        print("Collection:", self.collection_name)
        print("=================================\n")

        must_conditions = []

        if filters:

            document_ids = filters.get("document_ids")

            if document_ids:

                must_conditions.append(
                    FieldCondition(
                        key=DOCUMENT_ID,
                        match=MatchAny(
                            any=document_ids
                        ),
                    )
                )

            workspace_id = filters.get(
                "workspace_id"
            )

            if workspace_id is not None:

                must_conditions.append(
                    FieldCondition(
                        key=WORKSPACE_ID,
                        match=MatchValue(
                            value=workspace_id
                        ),
                    )
                )

            uploaded_by = filters.get(
                "uploaded_by"
            )

            if uploaded_by is not None:

                must_conditions.append(
                    FieldCondition(
                        key=UPLOADED_BY,
                        match=MatchValue(
                            value=uploaded_by
                        ),
                    )
                )

            repository_id = filters.get("repository_id")

            if repository_id is not None:

                must_conditions.append(
                    FieldCondition(
                        key=REPOSITORY_ID,
                        match=MatchValue(
                            value=str(repository_id),
                        ),
                    )
                )
            
            
            knowledge_type = filters.get(
                "knowledge_type"
            )

            if isinstance(
                knowledge_type,
                list,
            ):

                must_conditions.append(
                    FieldCondition(
                        key=KNOWLEDGE_TYPE,
                        match=MatchAny(
                            any=knowledge_type,
                        ),
                    )
                )

            elif knowledge_type:

                must_conditions.append(
                    FieldCondition(
                        key=KNOWLEDGE_TYPE,
                        match=MatchValue(
                            value=knowledge_type,
                        ),
                    )
                )
            
            
            file_type = filters.get("file_type")

            if file_type:

                must_conditions.append(
                    FieldCondition(
                        key=FILE_TYPE,
                        match=MatchValue(
                            value=file_type,
                        ),
                    )
                )
            
            extension = filters.get("extension")

            if extension:

                must_conditions.append(
                    FieldCondition(
                        key=EXTENSION,
                        match=MatchValue(
                            value=extension,
                        ),
                    )
                )
            
            filename = filters.get(
                "filename"
            )

            if filename:

                must_conditions.append(
                    FieldCondition(
                        key="filename",
                        match=MatchValue(
                            value=filename,
                        ),
                    )
                )
            
            title = filters.get(
                "title"
            )

            if title:

                must_conditions.append(
                    FieldCondition(
                        key="title",
                        match=MatchValue(
                            value=title,
                        ),
                    )
                )
                
            drive_file_id = filters.get("drive_file_id")

            if drive_file_id:

                must_conditions.append(
                    FieldCondition(
                        key=DRIVE_FILE_ID,
                        match=MatchValue(
                            value=drive_file_id,
                        ),
                    )
                )
                
            sql_database_id = filters.get(
                "sql_database_id"
            )

            if sql_database_id:

                must_conditions.append(
                    FieldCondition(
                        key="sql_database_id",
                        match=MatchValue(
                            value=sql_database_id,
                        ),
                    )
                )


            report_id = filters.get(
                "report_id"
            )

            if report_id:

                must_conditions.append(
                    FieldCondition(
                        key="report_id",
                        match=MatchValue(
                            value=report_id,
                        ),
                    )
                )
                
        if filters:

            logger.info(
                "Applying Qdrant Filters: %s",
                filters,
            )

        query_filter = (
            Filter(must=must_conditions)
            if must_conditions
            else None
        )

        logger.debug(
            "Searching collection '%s' | limit=%d threshold=%.2f",
            self.collection_name,
            limit,
            threshold,
        )
        
        started = time.perf_counter()
        
        logger.info(
            "Vector search completed in %.2f ms",
            (time.perf_counter() - started) * 1000,
        )
        
        if hasattr(self.client, "query_points"):
            try:
                print("Using query_points()")
                
                print("\n========== SEARCH FILTER ==========")
                print(filters)
                print("===================================\n")

                results = self.client.query_points(
                    collection_name=self.collection_name,
                    query=embedding,
                    query_filter=query_filter,
                    limit=limit,
                ).points
                
                print("\n========== SEARCH RESULTS ==========")
                print("Results :", len(results))

                for item in results:
                    print(item.payload)

                print("====================================\n")

                print("Raw Results:", len(results))

                count = self.client.count(
                    collection_name=self.collection_name,
                    exact=True,
                ).count

                print("Total Points:", count)
                
                print("\n========== QDRANT ==========")
                print("Collection :", self.collection_name)
                print("Total Points :", count)
                print("============================\n")

                logger.info("=" * 80)
                logger.info("RAW QDRANT RESULTS: %d", len(results))

                for point in results:
                    logger.info(
                        "score=%.4f document=%s chunk=%s",
                        point.score,
                        (point.payload or {}).get("document_id"),
                        (point.payload or {}).get("chunk_id"),
                    )

                logger.info("=" * 80)

            except Exception:
                logger.exception("Vector search failed.")
                raise
        else:

            print("Using search()")

            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=embedding,
                query_filter=query_filter,
                limit=limit,
            )

            print("Raw Results:", len(results))

            count = self.client.count(
                collection_name=self.collection_name,
                exact=True,
            ).count

            print("Total Points:", count)

        results = [
            item
            for item in results
            if item.score >= threshold
        ]
        
        logger.debug(
            "Retrieved %d vectors.",
            len(results),
        )

        response = []

        for item in results:
            payload = item.payload or {}

            response.append(
                {
                    "vector_score": float(item.score),

                    "document_id": payload.get(DOCUMENT_ID),
                    "repository_id": payload.get(REPOSITORY_ID),
                    "drive_file_id": payload.get(DRIVE_FILE_ID),

                    "chunk_id": payload.get("chunk_id"),
                    "chunk_index": payload.get("chunk_index"),

                    "title": payload.get("title"),
                    "filename": payload.get("filename"),

                    "page_number": payload.get("page_number"),

                    "uploaded_by": payload.get(UPLOADED_BY),
                    "workspace_id": payload.get(WORKSPACE_ID),

                    "knowledge_type": payload.get(
                        KNOWLEDGE_TYPE,
                        "document",
                    ),

                    "file_type": payload.get(FILE_TYPE),
                    "extension": payload.get(EXTENSION),

                    "token_count": payload.get("token_count"),
                    "character_count": payload.get("character_count"),

                    "text": payload.get("text"),

                    "ocr_text": payload.get("ocr_text"),
                    "image_summary": payload.get("image_summary"),
                    "caption": payload.get("caption"),
                    "objects": payload.get("objects", []),

                    "processing_status": payload.get(
                        "processing_status",
                    ),

                    "embedding_model": payload.get(
                        "embedding_model",
                    ),

                    "schema_version": payload.get(
                        "schema_version",
                    ),

                    "score": float(item.score),
                    "reranker_score": payload.get(
                        "reranker_score",
                    ),
                }
            )
        
        knowledge_stats: dict[str, int] = {}

        for item in response:

            knowledge = item.get(
                "knowledge_type",
                "document",
            )

            knowledge_stats[knowledge] = (
                knowledge_stats.get(
                    knowledge,
                    0,
                )
                + 1
            )

        logger.info(
            "Knowledge Distribution: %s",
            knowledge_stats,
        )

        return response

    # ==========================================================
    # Delete Document
    # ==========================================================

    def delete_document_vectors(
        self,
        document_id: int,
    ) -> None:

        logger.info(
            "Deleting vectors for document %d",
            document_id,
        )
        
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key=DOCUMENT_ID,
                        match=MatchValue(
                            value=document_id,
                        ),
                    )
                ]
            ),
        )

    # ==========================================================
    # Delete Collection
    # ==========================================================

    def delete_collection(self) -> None:

        logger.warning(
            "Deleting Qdrant collection '%s'.",
            self.collection_name,
        )

        self.client.delete_collection(
            self.collection_name
        )

        QdrantService._collection_initialized = False