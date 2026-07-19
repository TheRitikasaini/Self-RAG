from app.rag.state import GraphState
from app.core.logger import logger

def create_retrieve_node(retriever):
    """
    Retrieve relevant documents for the user's question.
    """

    def retrieve(state: GraphState) -> GraphState:
        logger.info("📥 Retrieving documents")

        question = state["question"]

        documents = retriever.invoke(question)

        logger.info("Retrieved %d document(s)", len(documents))


        for doc in documents:
            logger.debug("Retrieved Document: %s", doc.metadata.get("title"))
            logger.debug("Metadata: %s", doc.metadata)

        return {"question": question, "documents": documents}  # type: ignore

    return retrieve
