from langgraph.graph import END, StateGraph
from app.rag.state import GraphState

from app.rag.retrieval import retrieve
from app.rag.generation import generate
from app.rag.graders import (
    grade_documents,
    grade_generation,
    grade_answer,
)
from app.rag.transform import transform_query
from app.rag.graph import decide_to_generate

workflow = StateGraph(GraphState)

# Define the nodes (the operational boxes)
workflow.add_node("retrieve", retrieve)
workflow.add_node("generate", generate)
workflow.add_node("transform_query", transform_query)

# Build the execution flow
workflow.set_entry_point("retrieve")
workflow.add_conditional_edges(
    "retrieve",
    decide_to_generate, # Function evaluating document grading results
    {
        "transform_query": "transform_query", # If docs fail verification, route here
        "generate": "generate",               # If docs pass, route here
    },
)
workflow.add_edge("transform_query", "retrieve") # Loop back to search with a better query
workflow.add_conditional_edges(
    "generate",
    grade_generation, # Function evaluating hallucinations and answer quality
    {
        "not grounded": "generate", # Hallucinated? Regenerate.
        "useful": END,               # Perfect? Finish execution.
        "not useful": "transform_query", # Wrong focus? Rewrite query and try entirely over.
    },
)

app = workflow.compile()