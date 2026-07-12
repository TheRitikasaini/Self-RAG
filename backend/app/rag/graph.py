from app.rag.state import GraphState
from app.rag.graders import (
    grade_generation,
    grade_answer,
)
from langgraph.graph import (
    START,
    END,
    StateGraph,
)
from app.rag.state import GraphState
from app.rag.retrieval import retrieve
from app.rag.graders import grade_documents
from app.rag.transform import transform_query
from app.rag.generation import generate

def decide_to_generate(state: GraphState) -> str:
    """
    Decide whether to generate an answer or rewrite the question.
    """

    print("---ASSESS GRADED DOCUMENTS---")

    if not state["documents"]:
        print(
            "---DECISION: ALL DOCUMENTS ARE NOT RELEVANT TO QUESTION, TRANSFORM QUERY---"
        )
        return "transform_query"

    print("---DECISION: GENERATE---")

    return "generate"

def grade_generation_v_documents_and_question(state: GraphState) -> str:
    """
    Decide what to do after answer generation.

    Returns:
        "not supported"
        "useful"
        "not useful"
    """

    print("---CHECK HALLUCINATIONS---")

    hallucination_grade = grade_generation(state)

    if hallucination_grade == "yes":

        print("---DECISION: GENERATION IS GROUNDED IN DOCUMENTS---")

        print("---GRADE GENERATION vs QUESTION---")

        answer_grade = grade_answer(state)

        if answer_grade == "yes":

            print("---DECISION: GENERATION ADDRESSES QUESTION---")

            return "useful"

        print("---DECISION: GENERATION DOES NOT ADDRESS QUESTION---")

        return "not useful"

    print("---DECISION: GENERATION IS NOT GROUNDED IN DOCUMENTS---")

    return "not supported"

def create_graph():

    workflow = StateGraph(GraphState)

    workflow.add_node("retrieve", retrieve)
    workflow.add_node("grade_documents", grade_documents)
    workflow.add_node("transform_query", transform_query)
    workflow.add_node("generate", generate)

    workflow.add_edge(START,"retrieve")

    workflow.add_edge("retrieve","grade_documents",)

    workflow.add_conditional_edges("grade_documents",
        decide_to_generate,
        {"transform_query": "transform_query",
            "generate": "generate",},
    )

    workflow.add_edge("transform_query","retrieve",)

    workflow.add_conditional_edges("generate",
        grade_generation_v_documents_and_question,
        {
            "not supported": "generate",
            "useful": END,
            "not useful": "transform_query",
        },
    )

    return workflow.compile()

graph = create_graph()

if __name__ == "__main__":

    inputs = {
        "question": "What is an LLM agent?"
    }

    try:
        result = graph.invoke(inputs) # type: ignore

        print("\nFINAL ANSWER\n")
        print(result["generation"])

    except Exception:
        print("\nWorkflow terminated due to an API error.")