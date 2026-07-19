from fastapi import APIRouter, Depends, HTTPException, status
from app.models.chat import ChatRequest, ChatData
from app.models.base import ApiResponse
from app.services.rag_service import RagService
from app.services.collection_service import CollectionService
from app.models.collection import CollectionCreate, CollectionData
from app.core.exceptions import RagServiceError

router = APIRouter()


def get_rag_service() -> RagService:
    return RagService()


def get_collection_service() -> CollectionService:
    return CollectionService()


@router.get("/", tags=["system"])
def root():
    return {
        "message": "Self-RAG API is running!"
    }



@router.get("/health", tags=["system"])
def health():
    return {
        "status": "healthy"
    }

@router.post("/chat", response_model=ApiResponse[ChatData], tags=["chat"])
def chat(request: ChatRequest, rag_service: RagService = Depends(get_rag_service)):
    try:
        result = rag_service.ask(request.question)
    except RagServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The answer service is temporarily unavailable. Please try again shortly.",
        ) from exc

    return ApiResponse(
        success=True,
        message="Answer generated successfully.",
        data=ChatData(
            question=result["question"],
            answer=result["answer"],
            sources=result["documents"]
        )
    )


@router.get("/collections", response_model=ApiResponse[list[CollectionData]], tags=["collections"])
def list_collections(collection_service: CollectionService = Depends(get_collection_service)):
    return ApiResponse(success=True, message="Collections retrieved.", data=collection_service.get_collections())


@router.post(
    "/collections",
    response_model=ApiResponse[CollectionData],
    status_code=status.HTTP_201_CREATED,
    tags=["collections"],
)
def create_collection(
    payload: CollectionCreate,
    collection_service: CollectionService = Depends(get_collection_service),
):
    return ApiResponse(
        success=True,
        message="Collection created.",
        data=collection_service.create_collection(payload),
    )
