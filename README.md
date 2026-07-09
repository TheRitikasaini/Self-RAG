# Self-RAG with Gemini & LangGraph

A production-oriented implementation of the **Self-RAG (Self-Reflective
Retrieval-Augmented Generation)** workflow using **Google Gemini**,
**LangGraph**, **LangChain**, and **ChromaDB**.

> This project follows the Self-RAG workflow described in the DataCamp
> tutorial while modernizing the implementation with Gemini and a
> modular Python project structure.

------------------------------------------------------------------------

## Features

-   Google Gemini (`gemini-2.5-flash`) for reasoning
-   Gemini Embeddings (`gemini-embedding-001`)
-   Persistent ChromaDB vector store
-   Web document ingestion
-   Recursive text chunking
-   Query rewriting
-   Document relevance grading
-   Hallucination detection
-   Answer quality evaluation
-   LangGraph workflow with conditional routing
-   Modular architecture

------------------------------------------------------------------------

## Project Structure

``` text
self-rag/
│
├── chroma_db/
├── src/
│   ├── config.py
│   ├── exceptions.py
│   ├── generation.py
│   ├── graders.py
│   ├── graph.py
│   ├── ingestion.py
│   ├── llm.py
│   ├── prompts.py
│   ├── retrieval.py
│   ├── schemas.py
│   ├── state.py
│   └── transform.py
│
├── requirements.txt
├── .env
└── README.md
```

------------------------------------------------------------------------

## Architecture

``` text
                    START
                      │
                      ▼
                 Retrieve
                      │
                      ▼
             Grade Documents
              ┌────────┴────────┐
              │                 │
              ▼                 ▼
      Transform Query       Generate
              ▲                 │
              │                 ▼
              └──────── Hallucination Check
                                │
                     ┌──────────┴──────────┐
                     ▼                     ▼
             Generate Again         Answer Grader
                                            │
                                   ┌────────┴────────┐
                                   ▼                 ▼
                           Transform Query          END
```

------------------------------------------------------------------------

## Tech Stack

-   Python 3.12
-   LangChain
-   LangGraph
-   Google Gemini API
-   ChromaDB
-   BeautifulSoup4
-   python-dotenv

------------------------------------------------------------------------

## Setup

### 1. Clone the repository

``` bash
git clone <your-repository-url>
cd self-rag
```

### 2. Install dependencies

``` bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file:

``` text
GOOGLE_API_KEY=your_api_key
USER_AGENT=SelfRAGBot/1.0
```

------------------------------------------------------------------------

## Build the Knowledge Base

Run this once to ingest documents and create the persistent Chroma
database.

``` bash
python -m src.ingestion
```

------------------------------------------------------------------------

## Run the Workflow

``` bash
python -m src.graph
```

------------------------------------------------------------------------

## Current Workflow

-   Retrieve relevant documents
-   Grade document relevance
-   Rewrite the query if retrieval is weak
-   Generate an answer
-   Verify the answer is grounded
-   Verify the answer addresses the question
-   Return the final response

------------------------------------------------------------------------

## Future Improvements

-   Streamlit web interface
-   Logging instead of print statements
-   Docker support
-   LangSmith tracing
-   Unit tests
-   Evaluation pipeline
-   Better retry/error handling
-   Conversation memory

------------------------------------------------------------------------

## Acknowledgements

-   DataCamp Self-RAG tutorial
-   LangGraph
-   LangChain
-   Google Gemini API
-   ChromaDB

------------------------------------------------------------------------

## License

This project is intended for educational and portfolio purposes.
