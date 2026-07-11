from langchain_core.prompts import PromptTemplate

from app.rag import llm


retrieval_grader_prompt = PromptTemplate(
    template="""
You are a grader assessing the relevance of a retrieved document to a user question.

Here is the retrieved document:

{document}

Here is the user question:

{question}

If the document contains information that is relevant to answering the question,
grade it as relevant.

It does not need to answer the entire question.
It only needs to contain relevant information.

Return only:

yes

or

no
""",
    input_variables=["document", "question"],
)

question_rewriter_prompt = PromptTemplate(
    template="""
You are a query rewriter for a Retrieval-Augmented Generation (RAG) system.

The vector store contains technical documents about:

- LLM-powered autonomous agents
- Prompt engineering
- Reward models
- Large language models and AI systems

Your task is to rewrite the user's question so it is better suited for semantic retrieval.

Do not change the user's intent.

If the question is ambiguous, assume it refers to the AI/LLM domain rather than unrelated topics.

Original question:

{question}

Return only the rewritten question.
""",
    input_variables=["question"],
)

rag_prompt = PromptTemplate(
    template="""
You are an assistant for question-answering tasks.

Use the following retrieved context to answer the question.

If you don't know the answer, just say that you don't know.

Keep the answer concise.

Question:
{question}

Context:
{context}

Answer:
""",
    input_variables=["question", "context"],
)

hallucination_grader_prompt = PromptTemplate(
    template="""
You are a grader assessing whether an LLM generation is grounded in or supported by a set of retrieved facts.

Give a binary score of 'yes' or 'no'.

'Yes' means the answer is grounded in or supported by the retrieved facts.

Retrieved facts:

{documents}

LLM generation:

{generation}
""",
    input_variables=["documents", "generation"],
)

answer_grader_prompt = PromptTemplate(
    template="""
You are a grader assessing whether an answer addresses or resolves a user's question.

Give a binary score of 'yes' or 'no'.

'Yes' means that the answer successfully resolves the user's question.

User question:

{question}

LLM generation:

{generation}
""",
    input_variables=["question", "generation"],
)