# Architecture Design

## System Overview

The system consists of three main components:
1.  **API Service (FastAPI)**: Handles HTTP requests, orchestrates business logic, and implements resilience patterns.
2.  **Vector Database (Qdrant)**: Stores text embeddings and metadata for efficient similarity search.
3.  **Simulated ML Service**: An internal module (simulating an external microservice) responsible for generating embeddings. It injects artificial latency and errors.

## Resilience Implementation

### The Problem
External ML services can be slow or flaky. We need to ensure:
- **Ingestion (POST)**: Attempts are made to process data even if the service hiccups (Transient failures).
- **Search (GET)**: The system fails fast if the service is down, preventing resource exhaustion (Cascading failures).

### Solutions

#### 1. Retry Strategy (Ingestion)
- **Library**: `tenacity`
- **Logic**: If the ML service returns a service unavailable error (Simulated 503), the system retries up to 3 times with a 1-second delay.
- **Why**: Ingestion is often asynchronous or less time-critical than search, so we prioritize eventual consistency/success over immediate failure.

#### 2. Circuit Breaker (Search)
- **Library**: `pybreaker`
- **Logic**:
    - **Closed**: Requests pass through.
    - **Open**: After 3 consecutive failures, the circuit opens. All subsequent requests fail immediately without calling the ML service.
    - **Half-Open**: After 10 seconds, one request is allowed through to test connectivity.
- **Why**: Search is user-facing and real-time. If the ML backend is down, we must stop hammering it and return a quick error to the user/frontend.

## Vector Database Integration
- **Concept**: We store texts as vectors.
- **Ingestion**: Text -> ML Service -> Vector -> Upsert Qdrant.
- **Search**: Query -> ML Service -> Vector -> Search Qdrant.
- **Schema**:
    - `id`: UUID
    - `vector`: 4-dimension float array (Simulated)
    - `payload`: Original text + metadata
