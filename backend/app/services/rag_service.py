from app.rag.graph import graph


class RagService:
    """
    Service layer responsible for interacting with the Self-RAG workflow.
    """

    def ask(self, question: str) -> dict:
        result = graph.invoke(
            {
                "question": question #type: ignore
            }
        )

        return {
            "question": result["question"],
            "answer": result["generation"],
            "documents": result["documents"],
        }