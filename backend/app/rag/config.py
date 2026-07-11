
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

COLLECTION_NAME = "self-rag"

PERSIST_DIRECTORY = str(BASE_DIR / "chroma_db")

EMBEDDING_MODEL = "models/gemini-embedding-001"

CHAT_MODEL = "gemini-2.5-flash"

CHUNK_SIZE = 3000
CHUNK_OVERLAP = 100

TOP_K = 1