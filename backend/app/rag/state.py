from typing import List, TypedDict

from langchain_core.documents import Document


class GraphState(TypedDict):
    """
    Represents the shared state of the Self-RAG graph.
    """
    original_question: str
    question: str
    documents: List[Document]
    generation: str
    rewrite_count: int
    generation_count: int
