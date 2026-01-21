from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.exceptions import UnexpectedResponse
from typing import List, Dict, Any, Optional
import logging
import uuid

from src.core.config import settings
from src.core.exceptions import VectorDBError

logger = logging.getLogger(__name__)

class VectorDBService:
    def __init__(self):
        self.client = QdrantClient(url=settings.VECTOR_DB_URL)
        self.collection_name = "documents"
        self._ensure_collection_exists()

    def _ensure_collection_exists(self):
        try:
            self.client.get_collection(self.collection_name)
        except UnexpectedResponse:
             # Collection likely doesn't exist
             logger.info(f"Creating collection {self.collection_name}")
             self.client.create_collection(
                 collection_name=self.collection_name,
                 vectors_config=models.VectorParams(size=4, distance=models.Distance.COSINE)
             )
        except Exception as e:
            logger.error(f"Failed to check/create collection: {e}")
            # Depending on strictness, we might raise or just log if we rely on healthcheck later

    def upsert_document(self, text: str, embedding: List[float], metadata: Optional[Dict[str, Any]] = None) -> str:
        try:
            doc_id = str(uuid.uuid4())
            payload = {"text": text}
            if metadata:
                payload.update(metadata)
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=doc_id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )
            return doc_id
        except Exception as e:
            logger.error(f"Error upserting document: {e}")
            raise VectorDBError(f"Database unavailable or error: {e}")

    def search(self, query_vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        try:
            search_result = self.client.query_points(
                collection_name=self.collection_name,
                query=query_vector,
                limit=top_k
            ).points
            
            results = []
            for hit in search_result:
                results.append({
                    "id": hit.id,
                    "text": hit.payload.get("text", ""),
                    "similarity_score": hit.score,
                    "metadata": {k:v for k,v in hit.payload.items() if k != "text"}
                })
            return results
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            raise VectorDBError(f"Search failed: {e}")

    def health_check(self) -> bool:
        try:
            # Simple check: list collections
            self.client.get_collections()
            return True
        except Exception:
            return False

vector_db_service = VectorDBService()
