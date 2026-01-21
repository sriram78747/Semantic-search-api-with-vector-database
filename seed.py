import requests
import time
import sys

API_URL = "http://localhost:8000/api"

documents = [
    {"text": "Artificial Intelligence is transforming the world.", "metadata": {"category": "tech"}},
    {"text": "The quick brown fox jumps over the lazy dog.", "metadata": {"category": "grammar"}},
    {"text": "Python is a popular programming language for data science.", "metadata": {"category": "coding"}},
    {"text": "FastAPI provides high performance and easy API building.", "metadata": {"category": "coding"}},
    {"text": "Resilience patterns like Circuit Breaker prevent cascading failures.", "metadata": {"category": "system-design"}},
    {"text": "Vector databases store data as high-dimensional vectors.", "metadata": {"category": "database"}}
]

def seed_documents():
    print("Waiting for API to be ready...")
    for _ in range(10):
        try:
            requests.get(f"{API_URL}/health")
            break
        except requests.exceptions.ConnectionError:
            time.sleep(1)
    else:
        print("API not reachable.")
        sys.exit(1)

    print("Seeding documents...")
    for doc in documents:
        try:
            response = requests.post(f"{API_URL}/documents", json=doc)
            if response.status_code == 201:
                print(f"Ingested: {doc['text'][:30]}...")
            else:
                print(f"Failed to ingest: {response.text}")
        except Exception as e:
            print(f"Error ingesting {doc['text'][:30]}: {e}")

if __name__ == "__main__":
    seed_documents()
