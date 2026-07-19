from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from app.models.chat import ChatRequest, ChatData
from app.models.base import ApiResponse
from app.services.rag_service import RagService
from app.services.collection_service import CollectionService
from app.models.collection import CollectionCreate, CollectionData
from app.core.exceptions import RagServiceError
from app.core.exceptions import DocumentIngestionError
from app.models.knowledge_base import DocumentLinksRequest, KnowledgeBaseData
from app.services.knowledge_base_service import KnowledgeBaseService

router = APIRouter()


def get_rag_service() -> RagService:
    return RagService()


def get_collection_service() -> CollectionService:
    return CollectionService()


def get_knowledge_base_service() -> KnowledgeBaseService:
    return KnowledgeBaseService()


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
    knowledge_base_service = KnowledgeBaseService()
    if not knowledge_base_service.get(request.knowledge_base_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Knowledge base not found.")
    try:
        result = rag_service.ask(request.question, request.knowledge_base_id)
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


@router.post(
    "/knowledge-bases/from-links",
    response_model=ApiResponse[KnowledgeBaseData],
    status_code=status.HTTP_201_CREATED,
    tags=["knowledge bases"],
)
def create_knowledge_base_from_links(
    payload: DocumentLinksRequest,
    knowledge_base_service: KnowledgeBaseService = Depends(get_knowledge_base_service),
):
    try:
        knowledge_base = knowledge_base_service.create_from_links(payload)
    except DocumentIngestionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    return ApiResponse(success=True, message="Links indexed successfully.", data=knowledge_base)


@router.post(
    "/knowledge-bases/from-files",
    response_model=ApiResponse[KnowledgeBaseData],
    status_code=status.HTTP_201_CREATED,
    tags=["knowledge bases"],
)
async def create_knowledge_base_from_files(
    files: list[UploadFile] = File(..., description="Up to five supported documents, 10 MB each."),
    knowledge_base_service: KnowledgeBaseService = Depends(get_knowledge_base_service),
):
    try:
        knowledge_base = await knowledge_base_service.create_from_files(files)
    except DocumentIngestionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    return ApiResponse(success=True, message="Files indexed successfully.", data=knowledge_base)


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
