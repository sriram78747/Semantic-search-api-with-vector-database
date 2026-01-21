import asyncio
import random
import time
from typing import List
import pybreaker
from tenacity import retry, stop_after_attempt, wait_fixed, retry_if_exception_type, before_sleep_log
import logging

from src.core.config import settings
from src.core.exceptions import MLServiceError, MLServiceUnavailableError

logger = logging.getLogger(__name__)

# Circuit Breaker Configuration
# It opens after `fail_max` failures, resets after `reset_timeout` seconds.
ml_circuit_breaker = pybreaker.CircuitBreaker(
    fail_max=settings.CIRCUIT_BREAKER_FAILURE_THRESHOLD,
    reset_timeout=settings.CIRCUIT_BREAKER_RESET_TIMEOUT_SECONDS,
    name="ml_inference_breaker"
)

class EmbeddingService:
    def __init__(self):
        self.failure_rate = settings.ML_FAILURE_RATE
        self.max_delay = settings.ML_DELAY_SECONDS_MAX

    def _simulate_network_call(self):
        """
        Simulates network call with random failures and delays.
        """
        # Simulate delay
        delay = random.uniform(0, self.max_delay) * 0.2 # keeping it small for default
        # But if we want to test timeouts, we might increase it. 
        # For now, let's just sleep a bit or sometimes sleep longer.
        # To make it more realistic based on 'occasion'
        if random.random() < 0.1: # 10% chance of long delay
             time.sleep(random.uniform(1, self.max_delay))
        else:
             time.sleep(random.uniform(0.1, 0.5))

        # Simulate failure
        if random.random() < self.failure_rate:
             raise MLServiceUnavailableError("Simulated ML Service 503 Unavailable")

    @retry(
        stop=stop_after_attempt(settings.RETRY_MAX_ATTEMPTS),
        wait=wait_fixed(settings.RETRY_DELAY_SECONDS),
        retry=retry_if_exception_type(MLServiceUnavailableError),
        reraise=True
    )
    def generate_embedding_with_retry(self, text: str) -> List[float]:
        """
        Generates embedding with Retry logic.
        Used for POST /documents (Ingestion).
        """
        try:
            self._simulate_network_call()
            # Mock embedding: simple deterministic vector based on text length or hash
            # real dims e.g. 768. Let's do small for demo: 4 dims.
            random.seed(text)
            return [random.random() for _ in range(4)]
        except MLServiceUnavailableError as e:
            logger.warning(f"Embedding generation failed, retrying... Error: {e}")
            raise e

    @ml_circuit_breaker
    def generate_embedding_with_circuit_breaker(self, text: str) -> List[float]:
        """
        Generates embedding with Circuit Breaker logic.
        Used for GET /search.
        """
        # Circuit breaker wraps this method.
        # If open, it raises CircuitBreakerError immediately.
        # If closed, it calls the method.
        
        # We REUSE the internal simulation logic, but we might NOT want retries here 
        # if the requirement implies failing fast prevents cascading failures.
        # However, usually you might retry INSIDE a circuit breaker or just fail fast.
        # The prompt says: "GET /api/search must utilize a Circuit Breaker pattern"
        self._simulate_network_call()
        random.seed(text)
        return [random.random() for _ in range(4)]

embedding_service = EmbeddingService()
