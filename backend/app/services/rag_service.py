from functools import lru_cache
from typing import Any

from app.core.exceptions import RagServiceError

@lru_cache
def _load_graph(knowledge_base_id: str) -> Any:
    from app.rag.graph import create_graph
    from app.rag.ingestion import create_retriever

    return create_graph(create_retriever(knowledge_base_id))


class RagService:
    """
    Service layer responsible for interacting with the Self-RAG workflow.
    """

    def _get_graph(self, knowledge_base_id: str) -> Any:
        """Load model and vector-store dependencies only when chat is used."""
        try:
            return _load_graph(knowledge_base_id)
        except Exception as exc:
            raise RagServiceError("The retrieval service is unavailable.") from exc

    def ask(self, question: str, knowledge_base_id: str) -> dict:
        try:
            result = self._get_graph(knowledge_base_id).invoke(
                {"question": question, "rewrite_count": 0, "generation_count": 0}
            )
        except RagServiceError:
            raise
        except Exception as exc:
            raise RagServiceError("The retrieval workflow could not complete.") from exc

        sources = []
        for doc in result["documents"]:
            sources.append({
                "title": doc.metadata.get("title", "Unknown Title"),
                "url": doc.metadata.get("source", "Unknown URL")
            })

        return {
            "question": result["question"],
            "answer": result["generation"],
            "documents": sources
        }
