import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from app.rag.config import COLLECTION_NAME, PERSIST_DIRECTORY, EMBEDDING_MODEL, TOP_K
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import WebBaseLoader
from app.rag.config import (
    COLLECTION_NAME,
    PERSIST_DIRECTORY,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)
from app.core.logger import logger

# Load environment variables
load_dotenv()

# Some websites reject requests without a User-Agent
os.environ["USER_AGENT"] = os.getenv(
    "USER_AGENT",
    "SelfRAGBot/1.0"
)

URLS = [
    "https://lilianweng.github.io/posts/2023-06-23-agent/",
    "https://lilianweng.github.io/posts/2023-03-15-prompt-engineering/",
    "https://lilianweng.github.io/posts/2024-04-12-reward-models/",
]


def load_documents():
    """Load documents from the predefined URLs."""

    logger.info("Loading documents...")

    loader = WebBaseLoader(URLS)
    documents = loader.load()

    logger.info(f"✅ Loaded {len(documents)} documents.")

    return documents


def split_documents(documents):
    """Split documents into smaller chunks for processing."""

    logger.info("Splitting documents into chunks...")

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    chunks = text_splitter.split_documents(documents)

    logger.info(f"✅ Created {len(chunks)} chunks.")

    return chunks

def create_embeddings():
    """Initialize Gemini embedding model."""

    logger.info("Initializing Gemini embeddings...")

    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL
    )

def build_vector_store():
    """
    Build and persist the Chroma vector store.
    """

    documents = load_documents()

    chunks = split_documents(documents)

    embeddings = create_embeddings()

    logger.info("Creating Chroma vector store...")

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIRECTORY,
    )

    logger.info("✅ Vector store created and saved.")

    return vector_store

def load_vector_store():
    """
    Load the persisted Chroma vector store.
    """

    embeddings = create_embeddings()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=PERSIST_DIRECTORY,
    )
    logger.info(f"✅ Loaded vector store with {vector_store._collection.count()} documents.")

    return vector_store

def create_retriever():
    """
    Create a retriever from the persisted vector store.
    """

    vector_store = load_vector_store()

    return vector_store.as_retriever(
        search_kwargs={"k": TOP_K}
    )

if __name__ == "__main__":

    build_vector_store()

    # docs = load_documents()
    # # print("\n----- First Document Preview -----\n")
    # # print(docs[0].page_content[:500])
    # # print("\n----- Metadata -----\n")
    # # print(docs[0].metadata)
    # chunks = split_documents(docs)
    # # print("\n----- First Chunk -----\n")
    # # print(chunks[5].page_content)

    # # print("\nChunk Length:", len(chunks[5].page_content))

    # # print("\nMetadata:")
    # # print(chunks[5].metadata)
    # embeddings = create_embeddings()
    # vector_store = create_vector_store(chunks, embeddings)

    # retriever = get_retriever(vector_store)

    # print("\nTesting retrieval...\n")

    # results = retriever.invoke("What is an LLM agent?")

    # print(f"Retrieved {len(results)} documents.\n")

    # for i, doc in enumerate(results, start=1):
    #     print(f"---------- Document {i} ----------")
    #     print(doc.page_content[:300])
    #     print()
