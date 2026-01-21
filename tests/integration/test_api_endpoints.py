from fastapi.testclient import TestClient
from unittest.mock import patch
import pytest
from src.main import app
from src.services.embedding_service import embedding_service
from src.services.vector_db_service import vector_db_service

client = TestClient(app)

def test_health_check_success():
    with patch.object(vector_db_service, 'health_check', return_value=True):
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

def test_ingest_document_success():
    # Mock embedding and vector db
    with patch.object(embedding_service, 'generate_embedding_with_retry', return_value=[0.1]*4), \
         patch.object(vector_db_service, 'upsert_document', return_value="doc_123"):
         
        response = client.post("/api/documents", json={"text": "Hello world", "metadata": {"source": "test"}})
        assert response.status_code == 201
        assert response.json()["id"] == "doc_123"

def test_search_documents_success():
    # Mock embedding and vector db
    with patch.object(embedding_service, 'generate_embedding_with_circuit_breaker', return_value=[0.1]*4), \
         patch.object(vector_db_service, 'search', return_value=[{"id": "doc_1", "text": "res", "similarity_score": 0.9}]):
         
        response = client.get("/api/search?query=hello")
        assert response.status_code == 200
        assert len(response.json()["results"]) == 1
