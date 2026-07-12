from pydoc import doc

from app.rag.ingestion import create_retriever
from app.rag.state import GraphState
from app.core.logger import logger

# Create the retriever once
retriever = create_retriever()


def retrieve(state: GraphState) -> GraphState:
    """
    Retrieve relevant documents for the user's question.
    """

    logger.info("📥 Retrieving documents")

    question = state["question"]

    documents = retriever.invoke(question)

    logger.info("Retrieved %d document(s)", len(documents))


    for i, doc in enumerate(documents):
        logger.debug(
            "Retrieved Document: %s",
            doc.metadata.get("title")
        )

        logger.debug(
            "Metadata: %s",
            doc.metadata
        )

    return {
        "question": question,
        "documents": documents,
    } # type: ignore

if __name__ == "__main__":
    state = {
        "question": "What is an LLM agent?"
    }

    result = retrieve(state) # type: ignore

    print(len(result["documents"]))