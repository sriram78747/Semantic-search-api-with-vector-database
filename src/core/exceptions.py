class MLServiceError(Exception):
    """Base exception for ML Service errors."""
    pass

class MLServiceUnavailableError(MLServiceError):
    """Raised when the ML service is 503 or unreachable."""
    pass

class VectorDBError(Exception):
    """Base exception for Vector Database errors."""
    pass
