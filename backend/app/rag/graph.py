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
from app.rag.retrieval import create_retrieve_node
from app.rag.graders import grade_documents
from app.rag.transform import transform_query
from app.rag.generation import generate
from app.core.logger import logger

MAX_REWRITES = 1
MAX_GENERATIONS = 2

def decide_to_generate(state: GraphState):

    logger.info("📋 Assessing retrieved documents")

    if state["documents"]:
        logger.info("➡️ Decision: Generate answer")
        return "generate"

    rewrite_count = state["rewrite_count"]

    if rewrite_count >= MAX_REWRITES:
        logger.info("➡️ Decision: No relevant documents found")
        return "no_answer"

    logger.info(
        "➡️ Decision: Rewrite query (%d/%d)",
        rewrite_count + 1,
        MAX_REWRITES,
    )

    return "transform_query"

def grade_generation_v_documents_and_question(state: GraphState) -> str:
    """
    Decide what to do after answer generation.

    Returns:
        "not supported"
        "useful"
        "not useful"
    """


    hallucination_grade = grade_generation(state)

    if hallucination_grade == "yes":

        logger.info("➡️ Decision: Generation is grounded")

        logger.info("📝 Validating generated answer")

        answer_grade = grade_answer(state)

        if answer_grade == "yes":

            logger.info("➡️ Decision: Answer accepted")

            return "useful"

        logger.info("➡️ Decision: Answer not useful")

        if state["rewrite_count"] >= MAX_REWRITES:
            return "no_answer"

        return "not useful"

    logger.info("➡️ Decision: Generation is NOT grounded")

    if state.get("generation_count", 0) >= MAX_GENERATIONS:
        logger.warning("Generation retry limit reached")
        return "no_answer"

    return "not supported"

def no_answer(state: GraphState):

    logger.warning(
        "No relevant documents found after multiple retrieval attempts."
    )

    return {
        "generation":
        (
            "I couldn't answer this question because the current "
            "knowledge base doesn't contain enough relevant information."
        )
    }

def create_graph(retriever):

    workflow = StateGraph(GraphState)

    workflow.add_node("retrieve", create_retrieve_node(retriever))
    workflow.add_node("grade_documents", grade_documents)
    workflow.add_node("transform_query", transform_query)
    workflow.add_node("generate", generate)
    workflow.add_node("no_answer",no_answer,)

    workflow.add_edge(START,"retrieve")

    workflow.add_edge("retrieve","grade_documents",)

    workflow.add_conditional_edges("grade_documents",
        decide_to_generate,
        {"transform_query": "transform_query",
            "generate": "generate",
            "no_answer": "no_answer",},
    )
    workflow.add_edge(
        "no_answer",
        END,
    )
    workflow.add_edge("transform_query","retrieve",)

    workflow.add_conditional_edges("generate",
        grade_generation_v_documents_and_question,
        {
            "not supported": "generate",
            "useful": END,
            "not useful": "transform_query",
            "no_answer": "no_answer",
        },
    )

    return workflow.compile()

if __name__ == "__main__":

    inputs = {
        "question": "What is an LLM agent?"
    }

    try:
        from app.rag.ingestion import create_retriever
        result = create_graph(create_retriever("your_collection_id")).invoke(inputs) # type: ignore

        print("\nFINAL ANSWER\n")
        print(result["generation"])

    except Exception:
        print("\nWorkflow terminated due to an API error.")
