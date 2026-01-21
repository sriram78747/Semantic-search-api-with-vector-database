import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_PORT: int = 8000
    VECTOR_DB_URL: str = "http://localhost:6333"
    ML_INFERENCE_SERVICE_URL: str = "http://localhost:8000/api/ml-inference"
    
    # ML Simulation
    ML_FAILURE_RATE: float = 0.2
    ML_DELAY_SECONDS_MAX: int = 5
    
    # Resilience
    RETRY_MAX_ATTEMPTS: int = 3
    RETRY_DELAY_SECONDS: int = 1
    CIRCUIT_BREAKER_FAILURE_THRESHOLD: int = 3
    CIRCUIT_BREAKER_RESET_TIMEOUT_SECONDS: int = 10

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
