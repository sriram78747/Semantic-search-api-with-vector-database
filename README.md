# Resilient Semantic Search API

A robust backend service for semantic search using **FastAPI** and **Qdrant**, demonstrating production-readiness patterns like **Retry** and **Circuit Breaker** to handle unstable external dependencies (simulated ML inference service).

## Features

- **Document Ingestion**: Text embedding generation and storage in Qdrant Vector DB.
- **Semantic Search**: Similarity search using generated embeddings.
- **Resilience**:
  - **Retry Strategy**: Exponential backoff for transient failures during ingestion.
  - **Circuit Breaker**: Fails fast when the ML service is unstable during search.
- **Microservices Ready**: Fully containerized with Docker and Docker Compose.

## Tech Stack

- **Language**: Python 3.11
- **Framework**: FastAPI
- **Vector Database**: Qdrant
- **Resilience Libraries**: `tenacity` (Retry), `pybreaker` (Circuit Breaker)
- **Containerization**: Docker, Docker Compose

## Setup & Running

### Prerequisites
- Docker and Docker Compose installed.

### Steps
1. **Clone the repository** (if applicable).
2. **Navigate to project directory**:
   ```bash
   cd my-semantic-search-api
   ```
3. **Start services**:
   ```bash
   docker-compose up --build
   ```
   This starts the API service on port `8000` and Qdrant on port `6333`.

### Seeding Data
Once the services are up, you can run the seeding script (requires python installed locally or run inside container):
```bash
# Locally (requires requests installed: pip install requests)
python seed.py

# Or inside container
docker-compose exec api-service python seed.py
```

## API Documentation

### POST /api/documents
Ingest a document.
**Request**:
```json
{
  "text": "Sample text",
  "metadata": {"author": "Me"}
}
```

### GET /api/search
Search for similar documents.
**Query**: `?query=example&top_k=5`
**Response**:
```json
{
    "results": [
        {
            "id": "uuid...",
            "text": "Sample text",
            "similarity_score": 0.85
        }
    ]
}
```

## Running Tests

Runs unit and integration tests inside the container:
```bash
docker-compose exec api-service pytest tests/
```
