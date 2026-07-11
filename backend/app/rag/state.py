from typing import List, TypedDict

from langchain_core.documents import Document


class GraphState(TypedDict):
    """
    Represents the shared state of the Self-RAG graph.
    """

    question: str
    documents: List[Document]
    generation: str