from app.rag.graders import question_rewriter_chain
from app.rag.state import GraphState
from app.rag.exceptions import handle_llm_error
from app.core.logger import logger

def transform_query(state: GraphState):
    """
    Rewrite the user's question to improve retrieval.
    """

    logger.info("🚀 Transform Query")

    question = state["question"]
    documents = state["documents"]

    try:
        better_question = question_rewriter_chain.invoke(
            {
                "question": question
            }
        )
    except Exception as e:
        handle_llm_error(e)
        raise

    logger.info("Original question: %s", question)
    logger.info("Rewritten question: %s", better_question.content)

    return {
        "question": better_question.content,
        "rewrite_count": state["rewrite_count"] + 1,
    }

if __name__ == "__main__":

    state = {
        "question": "What is react?",
        "documents": [],
        "rewrite_count": 0
    }

    result = transform_query(state) # type: ignore

    print(result["question"])