from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import logging
from pybreaker import CircuitBreakerError

from src.services.embedding_service import embedding_service
from src.services.vector_db_service import vector_db_service
from src.core.exceptions import MLServiceUnavailableError, VectorDBError

router = APIRouter()
logger = logging.getLogger(__name__)

# Request Models
class DocumentIngestRequest(BaseModel):
    text: str
    metadata: Optional[Dict[str, Any]] = None

class SearchRequest(BaseModel):
    # This might be a GET query parameter model, but standard practice usually puts simple params in signature.
    # However, sometimes POST is used for complex search queries. 
    # The requirement says GET /api/search with query params.
    pass

class SearchResultItem(BaseModel):
    id: str
    text: str
    similarity_score: float
    metadata: Optional[Dict[str, Any]] = None

class SearchResponse(BaseModel):
    results: List[SearchResultItem]

class IngestResponse(BaseModel):
    id: str
    status: str

# Endpoints

@router.post("/documents", response_model=IngestResponse, status_code=status.HTTP_201_CREATED)
async def ingest_document(request: DocumentIngestRequest):
    """
    Ingest a new document.
    Uses Retry Strategy for ML embedding generation.
    """
    try:
        # Generate embedding with Retry
        embedding = embedding_service.generate_embedding_with_retry(request.text)
        
        # Upsert to Vector DB
        doc_id = vector_db_service.upsert_document(
            text=request.text,
            embedding=embedding,
            metadata=request.metadata
        )
        
        return IngestResponse(id=doc_id, status="ingested")
    
    except MLServiceUnavailableError as e:
        logger.error(f"Ingestion failed due to ML service: {e}")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="ML Service Unavailable")
    except VectorDBError as e:
        logger.error(f"Ingestion failed due to Vector DB: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Vector DB Error")
    except Exception as e:
        logger.exception("Unexpected error during ingestion")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal Server Error")


@router.get("/search", response_model=SearchResponse)
async def search_documents(query: str, top_k: int = 5):
    """
    Perform semantic search.
    Uses Circuit Breaker for ML embedding generation.
    """
    try:
        # Generate query embedding with Circuit Breaker
        query_vector = embedding_service.generate_embedding_with_circuit_breaker(query)
        
        # Search in Vector DB
        results = vector_db_service.search(query_vector, top_k)
        
        return SearchResponse(results=results)
    
    except CircuitBreakerError:
        logger.warning("Circuit breaker is OPEN. Rejecting search request.")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="ML Service Circuit Breaker Open")
    except MLServiceUnavailableError:
        # If circuit is closed but service fails (and we don't retry here optionally)
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="ML Service Unavailable")
    except VectorDBError as e:
        logger.error(f"Search failed due to Vector DB: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Vector DB Error")
    except Exception:
        logger.exception("Unexpected error during search")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal Server Error")

@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    Checks vector DB connectivity.
    """
    # Simple check for ML service? Usually just check DB and self.
    # ML service is internal simulation, effectively "self" but we can check if DB is up.
    db_healthy = vector_db_service.health_check()
    if db_healthy:
        return {"status": "ok", "vector_db": "connected"}
    else:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Vector DB unavailable")

@router.api_route("/ml-inference", methods=["POST", "GET"])
async def ml_inference_simulation(text: Optional[str] = None):
    """
    Simulated internal endpoint if we wanted to call it via HTTP.
    For this implementation, EmbeddingService calls internal methods directly,
    but this endpoint exists to satisfy the requirement of 'Simulated ML Inference Service'
    being reachable if we were to decouple it.
    """
    # This is just a placeholder to show where it would be.
    # The actual logic is inside EmbeddingService._simulate_network_call
    return {"status": "simulated"}
