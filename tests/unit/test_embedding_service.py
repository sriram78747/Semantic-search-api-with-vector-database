from unittest.mock import MagicMock, patch
import pybreaker
from src.services.embedding_service import embedding_service, ml_circuit_breaker, MLServiceUnavailableError

@pytest.fixture(autouse=True)
def reset_breaker():
    ml_circuit_breaker.close()
    yield
    ml_circuit_breaker.close()

def test_retry_on_failure():
    """
    Test that generate_embedding_with_retry retries on MLServiceUnavailableError.
    """
    # We mock _simulate_network_call to fail twice then succeed
    with patch.object(embedding_service, '_simulate_network_call') as mock_sim:
        mock_sim.side_effect = [
            MLServiceUnavailableError("Fail 1"),
            MLServiceUnavailableError("Fail 2"),
            None # Success
        ]
        
        # Should succeed eventually
        embedding = embedding_service.generate_embedding_with_retry("test")
        assert len(embedding) == 4
        assert mock_sim.call_count == 3

def test_circuit_breaker_opens():
    """
    Test that circuit breaker opens after threshold failures.
    Threshold is 3 locally for testing, we might need to mock config if it's different.
    """
    # Ensure failure rate is high or force failure
    with patch.object(embedding_service, '_simulate_network_call') as mock_sim:
        mock_sim.side_effect = MLServiceUnavailableError("Fail")
        
        # 3 failures to open (assuming config is 3)
        with pytest.raises(MLServiceUnavailableError):
            embedding_service.generate_embedding_with_circuit_breaker("test1")
        with pytest.raises(MLServiceUnavailableError):
            embedding_service.generate_embedding_with_circuit_breaker("test2")
        with pytest.raises(MLServiceUnavailableError):
            embedding_service.generate_embedding_with_circuit_breaker("test3")
            
        # 4th call should raise CircuitBreakerError immediately
        with pytest.raises(pybreaker.CircuitBreakerError):
            embedding_service.generate_embedding_with_circuit_breaker("test4")
