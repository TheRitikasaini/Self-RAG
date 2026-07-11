from app.rag.llm import create_llm
from app.rag.prompts import retrieval_grader_prompt, question_rewriter_prompt, rag_prompt, hallucination_grader_prompt, answer_grader_prompt
from app.rag.schemas import BinaryScore
from app.rag.state import GraphState
from app.rag.retrieval import retrieve
from app.rag.exceptions import handle_llm_error

llm = create_llm()

structured_llm = llm.with_structured_output(BinaryScore)

retrieval_grader = retrieval_grader_prompt | structured_llm


document_grader_chain = (
    retrieval_grader_prompt
    | llm.with_structured_output(BinaryScore)
)

question_rewriter_chain = (
    question_rewriter_prompt
    | llm
)

generation_chain = (
    rag_prompt
    | llm
)

hallucination_grader_chain = (
    hallucination_grader_prompt
    | llm.with_structured_output(BinaryScore)
)

answer_grader_chain = (
    answer_grader_prompt
    | llm.with_structured_output(BinaryScore)
)


def grade_documents(state: GraphState):
    """
    Determine whether the retrieved documents are relevant to the question.
    """

    print("--- CHECK DOCUMENT RELEVANCE ---")

    question = state["question"]
    documents = state["documents"]

    filtered_docs = []

    for doc in documents:
        try:
            score = retrieval_grader.invoke(
                {
                    "question": question,
                    "document": doc.page_content,
                }
            )
        except Exception as e:
            handle_llm_error(e)
            continue

        grade = score.binary_score.strip().lower() # type: ignore

        if grade == "yes":

            print("✅ Relevant document")

            filtered_docs.append(doc)

        else:

            print("❌ Irrelevant document")
    print(f"Relevant documents after grading: {len(filtered_docs)}")
    return {
        "question": question,
        "documents": filtered_docs,
    }

def grade_generation(state: GraphState):
    """
    Determine whether the generated answer is grounded in the retrieved documents.
    """

    print("---CHECK HALLUCINATIONS---")

    documents = state["documents"]
    generation = state["generation"]

    documents_text = "\n\n".join(
        doc.page_content for doc in documents
    )

    try:
        score = hallucination_grader_chain.invoke(
            {
                "documents": documents_text,
                "generation": generation,
            }
        )
    except Exception as e:
        handle_llm_error(e)
        raise

    grade = score.binary_score.strip().lower() #type: ignore

    print(f"Hallucination Grade: {grade}")

    return grade

def grade_answer(state: GraphState):
    """
    Determine whether the generated answer resolves the user's question.
    """

    print("---CHECK ANSWER QUALITY---")

    question = state["question"]
    generation = state["generation"]

    try:
        score = answer_grader_chain.invoke(
            {
                "question": question,
                "generation": generation,
            }
        )
    except Exception as e:
        handle_llm_error(e)
        raise

    grade = score.binary_score.strip().lower() # type: ignore

    print(f"Answer Grade: {grade}")

    return grade
