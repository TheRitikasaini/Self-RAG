from src.state import GraphState
from src.graders import generation_chain
from src.exceptions import handle_llm_error


def generate(state: GraphState):
    """
    Generate an answer using the retrieved documents.
    """

    print("---GENERATE---")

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
    }

if __name__ == "__main__":

    from src.retrieval import retrieve
    from src.graders import grade_documents

    state = {
        "question": "What is an LLM agent?"
    }

    state = retrieve(state) # type: ignore

    state = grade_documents(state)

    state = generate(state) # type: ignore

    print(state["generation"])