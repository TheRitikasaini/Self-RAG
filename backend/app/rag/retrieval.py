from app.rag.ingestion import create_retriever
from app.rag.state import GraphState
# Create the retriever once
retriever = create_retriever()


def retrieve(state: GraphState) -> GraphState:
    """
    Retrieve relevant documents for the user's question.
    """

    print("--- RETRIEVE ---")

    question = state["question"]

    documents = retriever.invoke(question)

    print(f"Retrieved {len(documents)} documents")


    for i, doc in enumerate(documents):
        print(f"\n----- Document {i+1} -----")
        print(f"Metadata: {doc.metadata}")
        print(doc.page_content[:500])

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