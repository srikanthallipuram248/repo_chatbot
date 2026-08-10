from __future__ import annotations

import logging
from pathlib import Path
from typing import Any
from threading import Lock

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


logger = logging.getLogger(__name__)


class QdrantService:
    """
    Generic vector-store gateway.

    Used by:
    - Documents
    - Repositories
    - Images
    - Google Drive
    - Databases
    - Future knowledge modules

    Responsibilities:
    - Collection management
    - Vector upsert
    - Vector search
    - Metadata filtering
    - Health checks
    - Vector deletion

    The search implementation supports both:
    - Newer Qdrant clients using query_points()
    - Older Qdrant clients using search()
    """

    _client: QdrantClient | None = None
    _client_lock = Lock()

    # =========================================================
    # Initialization
    # =========================================================

    def __init__(self) -> None:
        self.collection_name = (
            settings.qdrant.QDRANT_COLLECTION
        )

        self.dimension = (
            settings.qdrant.EMBEDDING_DIMENSION
        )

        self.threshold = getattr(
            settings.qdrant,
            "SEARCH_SCORE_THRESHOLD",
            0.0,
        )

        self.client = self._get_client()

        self._ensure_collection()

    # =========================================================
    # Client
    # =========================================================

    @classmethod
    def _get_client(
        cls,
    ) -> QdrantClient:
        """
        Return the single shared Qdrant client.

        Supports:

        - Local embedded Qdrant
        - Remote Qdrant server

        The client creation is protected by a lock because
        repository processing and chat retrieval can initialize
        Qdrant concurrently.
        """

        # Fast path:
        # Client already exists.
        if cls._client is not None:
            return cls._client

        # Only one thread can create the local Qdrant client.
        with cls._client_lock:

            # Double-check after acquiring the lock.
            #
            # Another thread may have created the client
            # while this thread was waiting.
            if cls._client is not None:
                return cls._client

            qdrant_url = getattr(
                settings.qdrant,
                "QDRANT_URL",
                None,
            )

            qdrant_api_key = getattr(
                settings.qdrant,
                "QDRANT_API_KEY",
                None,
            )

            # =====================================================
            # Qdrant Server
            # =====================================================

            if qdrant_url:

                logger.info(
                    "Connecting to Qdrant server: %s",
                    qdrant_url,
                )

                cls._client = QdrantClient(
                    url=qdrant_url,
                    api_key=qdrant_api_key or None,
                )

            # =====================================================
            # Local Embedded Qdrant
            # =====================================================

            else:

                path = Path(
                    settings.qdrant.QDRANT_STORAGE_PATH
                )

                path.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                logger.info(
                    "Using local Qdrant storage: %s",
                    path,
                )

                cls._client = QdrantClient(
                    path=str(path),
                )

            return cls._client

    # =========================================================
    # Collection
    # =========================================================

    def _ensure_collection(
        self,
    ) -> None:

        collections = (
            self.client.get_collections()
        )

        exists = any(
            collection.name == self.collection_name
            for collection in collections.collections
        )

        if not exists:
            self._create_collection()

        # Payload indexes are useful with Qdrant Server.
        # Local embedded Qdrant does not use them.
        qdrant_url = getattr(
            settings.qdrant,
            "QDRANT_URL",
            None,
        )

        if qdrant_url:
            self._ensure_payload_indexes()



    def _create_collection(
        self,
    ) -> None:
        logger.info(
            "Creating Qdrant collection: %s",
            self.collection_name,
        )

        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=self.dimension,
                distance=Distance.COSINE,
            ),
        )

        

    def _ensure_payload_indexes(
        self,
    ) -> None:
        """
        Ensure commonly filtered payload fields have indexes.

        Local embedded Qdrant may report that payload indexes
        have no effect. That warning is harmless for development.
        """

        indexes = {
            "document_id": "integer",
            "workspace_id": "integer",
            "uploaded_by": "integer",
            "repository_id": "keyword",
            "knowledge_type": "keyword",
            "file_type": "keyword",
            "extension": "keyword",
            "drive_file_id": "keyword",
            "filename": "keyword",
            "source_type": "keyword",
            "source_id": "keyword",
        }

        for field, schema in indexes.items():
            self._create_payload_index(
                field=field,
                schema=schema,
            )

    def _create_payload_index(
        self,
        *,
        field: str,
        schema: str,
    ) -> None:
        try:
            self.client.create_payload_index(
                collection_name=self.collection_name,
                field_name=field,
                field_schema=schema,
            )

        except Exception as exc:
            logger.debug(
                "Payload index already exists or "
                "could not be created: field=%s error=%s",
                field,
                exc,
            )

    # =========================================================
    # Health
    # =========================================================

    def health_check(
        self,
    ) -> bool:
        try:
            self.client.get_collections()
            return True

        except Exception:
            logger.exception(
                "Qdrant health check failed."
            )
            return False

    # =========================================================
    # Write
    # =========================================================

    def upsert_chunk(
        self,
        *,
        chunk_id: str | int,
        embedding: list[float],
        payload: dict[str, Any],
    ) -> None:

        self._validate_vector(
            embedding
        )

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

    def upsert_chunks(
        self,
        chunks: list[dict[str, Any]],
        batch_size: int = 1000,
    ) -> int:

        if not chunks:
            return 0

        if batch_size <= 0:
            raise ValueError(
                "batch_size must be greater than zero."
            )

        points: list[PointStruct] = []

        for chunk in chunks:
            embedding = chunk.get(
                "embedding"
            )

            if not embedding:
                raise ValueError(
                    "Every chunk must contain an embedding."
                )

            self._validate_vector(
                embedding
            )

            points.append(
                PointStruct(
                    id=str(
                        chunk["chunk_id"]
                    ),
                    vector=embedding,
                    payload=chunk.get(
                        "payload",
                        {},
                    ),
                )
            )

        for start in range(
            0,
            len(points),
            batch_size,
        ):
            batch = points[
                start : start + batch_size
            ]

            self.client.upsert(
                collection_name=self.collection_name,
                points=batch,
            )

        logger.info(
            "Qdrant upsert completed | "
            "collection=%s vectors=%d",
            self.collection_name,
            len(points),
        )

        return len(points)

    # =========================================================
    # Search
    # =========================================================

    def search_vectors(
        self,
        *,
        embedding: list[float],
        limit: int = 20,
        score_threshold: float | None = None,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Search vectors with optional metadata filters.

        Supports both Qdrant client APIs:

        Newer clients:
            client.query_points(...)

        Older clients:
            client.search(...)

        Example filters:

            {
                "document_id": [10, 20],
                "knowledge_type": "document"
            }

        Multiple values use OR semantics within a field.

        Different fields use AND semantics.
        """

        self._validate_vector(
            embedding
        )

        if limit <= 0:
            return []

        threshold = (
            self.threshold
            if score_threshold is None
            else score_threshold
        )

        query_filter = self._build_filter(
            filters or {}
        )

        logger.debug(
            "Qdrant vector search started | "
            "collection=%s limit=%d threshold=%s filters=%s",
            self.collection_name,
            limit,
            threshold,
            filters,
        )

        try:
            results = self._search_compatible(
                embedding=embedding,
                limit=limit,
                score_threshold=threshold,
                query_filter=query_filter,
            )
            
            logger.info(
                "Qdrant search results | count=%d | top_scores=%s",
                len(results),
                [
                    round(float(getattr(point, "score", 0.0)), 4)
                    for point in results[:10]
                ],
            )

        except Exception:
            logger.exception(
                "Qdrant vector search failed | "
                "collection=%s",
                self.collection_name,
            )
            raise

        logger.info(
            "Qdrant search completed | "
            "collection=%s results=%d filters=%s",
            self.collection_name,
            len(results),
            filters,
        )
        
        logger.info(
            "Qdrant search results | count=%d | top_scores=%s",
            len(results),
            [
                round(float(getattr(point, "score", 0.0)), 4)
                for point in results[:10]
            ],
        )

        return [
            self._result(point)
            for point in results
        ]



    # =========================================================
    # SCROLL / LOAD PAYLOADS
    # =========================================================

    def scroll(
        self,
        *,
        filters: dict[str, Any] | None = None,
        limit: int = 5000,
    ) -> list[dict[str, Any]]:
        """
        Retrieve stored Qdrant payloads without semantic similarity.

        Used by lexical/BM25 retrieval for knowledge sources such
        as repositories.

        Example:

            filters={
                "repository_id": repository_id,
                "source_type": "repository",
            }

        Returns normalized retrieval documents containing the
        original payload metadata and content.
        """

        if limit <= 0:
            return []

        query_filter = self._build_filter(
            filters or {},
        )

        logger.info(
            "Qdrant payload scroll started | "
            "collection=%s | limit=%d | filters=%s",
            self.collection_name,
            limit,
            filters,
        )

        results: list[dict[str, Any]] = []

        offset = None

        try:
            while len(results) < limit:
                batch_limit = min(
                    256,
                    limit - len(results),
                )

                points, next_offset = (
                    self.client.scroll(
                        collection_name=self.collection_name,
                        scroll_filter=query_filter,
                        limit=batch_limit,
                        offset=offset,
                        with_payload=True,
                        with_vectors=False,
                    )
                )

                if not points:
                    break

                for point in points:
                    payload = dict(
                        getattr(
                            point,
                            "payload",
                            None,
                        )
                        or {},
                    )

                    point_id = getattr(
                        point,
                        "id",
                        None,
                    )

                    result = {
                        **payload,
                        "chunk_id": str(
                            payload.get(
                                "chunk_id",
                                point_id,
                            )
                        ),
                    }

                    results.append(result)

                    if len(results) >= limit:
                        break

                if next_offset is None:
                    break

                offset = next_offset

        except Exception:
            logger.exception(
                "Qdrant payload scroll failed | "
                "collection=%s | filters=%s",
                self.collection_name,
                filters,
            )
            raise

        logger.info(
            "Qdrant payload scroll completed | "
            "collection=%s | results=%d",
            self.collection_name,
            len(results),
        )

        return results

    # =========================================================
    # Compatible Search
    # =========================================================

    def _search_compatible(
        self,
        *,
        embedding: list[float],
        limit: int,
        score_threshold: float,
        query_filter: Filter | None,
    ) -> list[Any]:
        """
        Use the Qdrant API available in the installed client.

        This prevents the application from breaking when the
        Qdrant Python package version differs between development
        and production.
        """

        # -----------------------------------------------------
        # New Qdrant API
        # -----------------------------------------------------

        query_points = getattr(
            self.client,
            "query_points",
            None,
        )

        if callable(query_points):
            logger.debug(
                "Using Qdrant query_points() API."
            )

            response = query_points(
                collection_name=self.collection_name,
                query=embedding,
                query_filter=query_filter,
                limit=limit,
                score_threshold=score_threshold,
            )

            return list(
                getattr(
                    response,
                    "points",
                    [],
                )
            )

        # -----------------------------------------------------
        # Legacy Qdrant API
        # -----------------------------------------------------

        search = getattr(
            self.client,
            "search",
            None,
        )

        if callable(search):
            logger.debug(
                "Using legacy Qdrant search() API."
            )

            kwargs: dict[str, Any] = {
                "collection_name": self.collection_name,
                "query_vector": embedding,
                "limit": limit,
            }

            if query_filter is not None:
                kwargs["query_filter"] = query_filter

            if score_threshold is not None:
                kwargs["score_threshold"] = (
                    score_threshold
                )

            return list(
                search(**kwargs)
            )

        raise RuntimeError(
            "Installed QdrantClient does not expose "
            "either query_points() or search(). "
            "Please check the installed qdrant-client version."
        )

    # =========================================================
    # Filters
    # =========================================================

    @staticmethod
    def _build_filter(
        filters: dict[str, Any],
    ) -> Filter | None:
        """
        Convert generic application filters into Qdrant filters.

        Example:

            {
                "document_id": [1, 2, 3],
                "repository_id": "repo-123"
            }

        becomes:

            document_id IN [1, 2, 3]
            AND repository_id = "repo-123"
        """

        conditions: list[
            FieldCondition
        ] = []

        for field, value in filters.items():

            if value is None:
                continue

            # -------------------------------------------------
            # Multiple values
            # -------------------------------------------------

            if isinstance(
                value,
                (list, tuple, set),
            ):
                values = list(value)

                if not values:
                    continue

                conditions.append(
                    FieldCondition(
                        key=field,
                        match=MatchAny(
                            any=values
                        ),
                    )
                )

                continue

            # -------------------------------------------------
            # Single value
            # -------------------------------------------------

            conditions.append(
                FieldCondition(
                    key=field,
                    match=MatchValue(
                        value=value
                    ),
                )
            )

        if not conditions:
            return None

        return Filter(
            must=conditions
        )

    # =========================================================
    # Result Mapping
    # =========================================================

    @staticmethod
    def _result(
        point: Any,
    ) -> dict[str, Any]:
        """
        Convert Qdrant result into the application's
        standard retrieval document.

        IMPORTANT:
        vector_score is preserved because the hybrid
        search layer consumes it.
        """

        payload = dict(
            getattr(
                point,
                "payload",
                None,
            )
            or {}
        )

        raw_score = getattr(
            point,
            "score",
            0.0,
        )

        try:
            score = float(
                raw_score or 0.0
            )
        except (
            TypeError,
            ValueError,
        ):
            score = 0.0

        return {
            **payload,

            # Generic score
            "score": score,

            # Explicit vector score consumed by
            # HybridSearchService
            "vector_score": score,
        }

    # =========================================================
    # Delete
    # =========================================================

    def delete_document_vectors(
        self,
        document_id: int,
    ) -> None:

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(
                            value=document_id
                        ),
                    )
                ]
            ),
        )

        logger.info(
            "Qdrant vectors deleted | document=%s",
            document_id,
        )

    # =========================================================
    # Validation
    # =========================================================

    def _validate_vector(
        self,
        embedding: list[float],
    ) -> None:

        if not embedding:
            raise ValueError(
                "Embedding cannot be empty."
            )

        if len(embedding) != self.dimension:
            raise ValueError(
                "Invalid embedding dimension: "
                f"expected={self.dimension}, "
                f"actual={len(embedding)}"
            )