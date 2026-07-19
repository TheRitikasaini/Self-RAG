import os

from dotenv import load_dotenv

# Some websites reject requests without a User-Agent. This must be set before
# importing WebBaseLoader, which reads the value during module initialization.
load_dotenv()
os.environ["USER_AGENT"] = os.getenv("USER_AGENT", "SelfRAGBot/1.0")

from langchain_chroma import Chroma
from app.rag.config import PERSIST_DIRECTORY, EMBEDDING_MODEL, TOP_K
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import WebBaseLoader
from app.rag.config import (
    PERSIST_DIRECTORY,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)
from app.core.logger import logger

def load_documents(urls: list[str]):
    """Load documents from user-submitted public URLs."""

    logger.info("Loading documents...")

    loader = WebBaseLoader(urls)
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

def build_vector_store_from_documents(documents, collection_name: str):
    """Chunk documents and persist them in an isolated Chroma collection."""
    chunks = split_documents(documents)

    embeddings = create_embeddings()

    logger.info("Creating Chroma vector store...")

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=collection_name,
        persist_directory=PERSIST_DIRECTORY,
    )

    logger.info("✅ Vector store created and saved.")

    return vector_store


def build_vector_store(urls: list[str], collection_name: str):
    """Build a vector store from user-submitted public URLs."""
    return build_vector_store_from_documents(load_documents(urls), collection_name)

def load_vector_store(collection_name: str):
    """
    Load the persisted Chroma vector store.
    """

    embeddings = create_embeddings()

    vector_store = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=PERSIST_DIRECTORY,
    )
    logger.info(f"✅ Loaded vector store with {vector_store._collection.count()} documents.")

    return vector_store

def create_retriever(collection_name: str):
    """
    Create a retriever from the persisted vector store.
    """

    vector_store = load_vector_store(collection_name)

    return vector_store.as_retriever(
        search_kwargs={"k": TOP_K}
    )
