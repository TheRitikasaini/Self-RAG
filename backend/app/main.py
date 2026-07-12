from fastapi import FastAPI

app = FastAPI(
    title="Self-RAG API",
    description="Backend API for the Self-RAG system",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "Self-RAG API is running!"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

