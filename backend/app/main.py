from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Self-RAG API",
    description="Backend API for the Self-RAG system",
    version="1.0.0",
)


app.include_router(router)
