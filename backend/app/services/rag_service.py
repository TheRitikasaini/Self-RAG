from app.rag.graph import graph

class RagService:
    """
    Service layer responsible for interacting with the Self-RAG workflow.
    """

    def ask(self, question: str) -> dict:
        result = graph.invoke(
            {
                "question": question, # type: ignore
                "rewrite_count": 0
            }
        )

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