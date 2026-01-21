from fastapi import FastAPI
import logging

from src.core.config import settings
from src.api.endpoints import router as api_router

# Configure logging
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Resilient Semantic Search API",
    description="A robust backend service for semantic search with resilience patterns.",
    version="1.0.0"
)

app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "Welcome to the Resilient Semantic Search API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.APP_PORT)
