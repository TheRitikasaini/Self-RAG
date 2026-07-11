from app.rag.graders import question_rewriter_chain
from app.rag.state import GraphState
from app.rag.exceptions import handle_llm_error


def transform_query(state: GraphState):
    """
    Rewrite the user's question to improve retrieval.
    """

    print("---TRANSFORM QUERY---")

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

    print(f"Original: {question}")
    print(f"Rewritten: {better_question.content}")

    return {
        "question": better_question.content,
        "documents": documents,
    }

if __name__ == "__main__":

    state = {
        "question": "What is react?",
        "documents": [],
    }

    result = transform_query(state) # type: ignore

    print(result["question"])