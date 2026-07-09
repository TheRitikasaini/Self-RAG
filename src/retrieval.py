from src.ingestion import create_retriever
from src.state import GraphState
# Create the retriever once
retriever = create_retriever()


def retrieve(state: GraphState) -> GraphState:
    """
    Retrieve relevant documents for the user's question.
    """

    print("--- RETRIEVE ---")

    question = state["question"]

    documents = retriever.invoke(question)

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