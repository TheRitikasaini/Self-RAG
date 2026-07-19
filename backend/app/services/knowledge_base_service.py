from datetime import datetime
import json
from pathlib import Path
import threading
from tempfile import TemporaryDirectory
from uuid import uuid4

from fastapi import UploadFile
from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader, TextLoader
from langchain_core.documents import Document
from PIL import Image
import pytesseract

from app.core.exceptions import DocumentIngestionError
from app.models.knowledge_base import DocumentLinksRequest, KnowledgeBaseData
from app.rag.ingestion import build_vector_store, build_vector_store_from_documents


class KnowledgeBaseService:
    """Creates and records isolated vector collections from user-provided links."""

    _lock = threading.Lock()
    _allowed_extensions = {".pdf", ".txt", ".md", ".docx", ".png", ".jpg", ".jpeg", ".webp"}
    _max_file_size = 10 * 1024 * 1024

    def __init__(self) -> None:
        self.file_path = Path(__file__).resolve().parents[2] / "data" / "knowledge_bases.json"

    def create_from_links(self, payload: DocumentLinksRequest) -> KnowledgeBaseData:
        knowledge_base_id = f"kb_{uuid4().hex}"
        urls = [str(url) for url in payload.urls]
        try:
            vector_store = build_vector_store(urls, knowledge_base_id)
            document_count = vector_store._collection.count()
        except Exception as exc:
            raise DocumentIngestionError(
                "We could not read one or more links. Confirm they are public HTML pages and try again."
            ) from exc

        if document_count == 0:
            raise DocumentIngestionError("The submitted links did not contain readable document text.")

        knowledge_base = KnowledgeBaseData(
            id=knowledge_base_id,
            source_urls=urls,
            document_count=document_count,
            created_at=datetime.now(),
        )
        self._save(self.list_all() + [knowledge_base])
        return knowledge_base

    async def create_from_files(self, files: list[UploadFile]) -> KnowledgeBaseData:
        if not files or len(files) > 5:
            raise DocumentIngestionError("Upload between one and five files.")

        knowledge_base_id = f"kb_{uuid4().hex}"
        source_names: list[str] = []
        try:
            with TemporaryDirectory(prefix="self-rag-") as temporary_directory:
                paths: list[Path] = []
                for file in files:
                    path = await self._save_upload(file, Path(temporary_directory))
                    paths.append(path)
                    source_names.append(file.filename or "uploaded-file")
                documents = self._load_uploaded_documents(paths, source_names)
                vector_store = build_vector_store_from_documents(documents, knowledge_base_id)
                document_count = vector_store._collection.count()
        except DocumentIngestionError:
            raise
        except Exception as exc:
            raise DocumentIngestionError("We could not extract readable text from the uploaded files.") from exc

        if document_count == 0:
            raise DocumentIngestionError("The uploaded files did not contain readable text.")

        knowledge_base = KnowledgeBaseData(
            id=knowledge_base_id,
            source_urls=source_names,
            document_count=document_count,
            created_at=datetime.now(),
        )
        self._save(self.list_all() + [knowledge_base])
        return knowledge_base

    async def _save_upload(self, upload: UploadFile, directory: Path) -> Path:
        filename = Path(upload.filename or "upload").name
        extension = Path(filename).suffix.lower()
        if extension not in self._allowed_extensions:
            allowed = ", ".join(sorted(self._allowed_extensions))
            raise DocumentIngestionError(f"Unsupported file type. Use: {allowed}.")
        content = await upload.read()
        if not content:
            raise DocumentIngestionError(f"{filename} is empty.")
        if len(content) > self._max_file_size:
            raise DocumentIngestionError(f"{filename} exceeds the 10 MB upload limit.")
        path = directory / f"{uuid4().hex}{extension}"
        path.write_bytes(content)
        return path

    def _load_uploaded_documents(self, paths: list[Path], source_names: list[str]) -> list[Document]:
        documents: list[Document] = []
        for path, source_name in zip(paths, source_names, strict=True):
            extension = path.suffix.lower()
            if extension == ".pdf":
                loaded = PyPDFLoader(str(path)).load()
            elif extension in {".txt", ".md"}:
                loaded = TextLoader(str(path), autodetect_encoding=True).load()
            elif extension == ".docx":
                loaded = Docx2txtLoader(str(path)).load()
            else:
                text = pytesseract.image_to_string(Image.open(path)).strip()
                loaded = [Document(page_content=text, metadata={})] if text else []

            if not loaded:
                raise DocumentIngestionError(f"No readable text was found in {source_name}.")
            for document in loaded:
                document.metadata["source"] = source_name
                document.metadata["title"] = source_name
            documents.extend(loaded)
        return documents

    def get(self, knowledge_base_id: str) -> KnowledgeBaseData | None:
        return next((item for item in self.list_all() if item.id == knowledge_base_id), None)

    def list_all(self) -> list[KnowledgeBaseData]:
        if not self.file_path.exists():
            return []
        with open(self.file_path, encoding="utf-8") as file:
            return [KnowledgeBaseData(**item) for item in json.load(file)]

    def _save(self, knowledge_bases: list[KnowledgeBaseData]) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.file_path.with_suffix(".tmp")
        with self._lock, open(temporary_path, "w", encoding="utf-8") as file:
            json.dump([item.model_dump(mode="json") for item in knowledge_bases], file, indent=2)
        temporary_path.replace(self.file_path)
