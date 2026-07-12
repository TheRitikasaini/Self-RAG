from fastapi import APIRouter
from app.models.chat import ChatRequest, ChatResponse
from app.services.rag_service import RagService

router = APIRouter()
def get_rag_service():
    return RagService()

@router.get("/")
def root():
    return {
        "message": "Self-RAG API is running!"
    }


@router.get("/health")
def health():
    return {
        "status": "healthy"
    }

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = get_rag_service().ask(request.question)

    return ChatResponse(
        question=result["question"],
        answer=result["answer"],
    )