import pytest
from unittest.mock import MagicMock, patch
from src.services.vector_db_service import VectorDBService, VectorDBError

def test_upsert_document_success():
    with patch("src.services.vector_db_service.QdrantClient") as MockClient:
        mock_instance = MockClient.return_value
        service = VectorDBService()
        
        doc_id = service.upsert_document("text", [0.1, 0.2, 0.3, 0.4])
        assert doc_id is not None
        mock_instance.upsert.assert_called_once()

def test_search_success():
    with patch("src.services.vector_db_service.QdrantClient") as MockClient:
        mock_instance = MockClient.return_value
        # Mock search result
        mock_hit = MagicMock()
        mock_hit.id = "123"
        mock_hit.score = 0.9
        mock_hit.payload = {"text": "result text", "author": "me"}
        mock_instance.query_points.return_value.points = [mock_hit]
        
        service = VectorDBService()
        results = service.search([0.1, 0.1, 0.1, 0.1])
        
        assert len(results) == 1
        assert results[0]["id"] == "123"
        assert results[0]["text"] == "result text" 
