from langchain_core.prompts import PromptTemplate

from app.rag import llm


retrieval_grader_prompt = PromptTemplate(
    template="""
You are evaluating whether a retrieved document contains enough information to answer the user's question.

Question:
{question}

Retrieved document:
{document}

Answer YES only if this document contains enough information to answer the user's question.

Do NOT answer YES just because the document is about the same general topic.

Return only:
yes
or
no
""",
    input_variables=["question", "document"],
)

question_rewriter_prompt = PromptTemplate(
    template="""
You are a query rewriter for a Retrieval-Augmented Generation (RAG) system.

Your task is to rewrite the user's query to improve vector search retrieval while preserving the original meaning.

Rules:
- Preserve the user's original intent.
- Do NOT answer the question.
- Do NOT introduce new topics.
- Do NOT remove important details.
- If the question is already clear, return it unchanged.
- If the question is unrelated to the knowledge base, DO NOT invent a different question. Return the original question unchanged.

User question:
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