from functools import lru_cache
from typing import Any

from app.core.exceptions import RagServiceError

@lru_cache
def _load_graph() -> Any:
    from app.rag.graph import create_graph

    return create_graph()


class RagService:
    """
    Service layer responsible for interacting with the Self-RAG workflow.
    """

    def _get_graph(self) -> Any:
        """Load model and vector-store dependencies only when chat is used."""
        try:
            return _load_graph()
        except Exception as exc:
            raise RagServiceError("The retrieval service is unavailable.") from exc

    def ask(self, question: str) -> dict:
        try:
            result = self._get_graph().invoke(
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
