from app.rag.state import GraphState
from app.rag.graders import generation_chain
from app.rag.exceptions import handle_llm_error
from app.core.logger import logger

def generate(state: GraphState):
    """
    Generate an answer using the retrieved documents.
    """

    logger.info("🤖 Generating response")

    question = state["question"]
    documents = state["documents"]

    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    try:
        response = generation_chain.invoke(
            {
                "question": question,
                "context": context,
            }
        )
    except Exception as e:
        handle_llm_error(e)
        raise

    return {
        "question": question,
        "documents": documents,
        "generation": response.content,
        "generation_count": state.get("generation_count", 0) + 1,
    }

if __name__ == "__main__":

    from app.rag.retrieval import retrieve
    from app.rag.graders import grade_documents

    state = {
        "question": "What is an LLM agent?"
    }

    state = retrieve(state) # type: ignore

    state = grade_documents(state)

    state = generate(state) # type: ignore

    logger.info(state["generation"])
