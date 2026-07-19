from pathlib import Path
import json
import threading
from uuid import uuid4
from datetime import datetime

from app.models.collection import CollectionCreate, CollectionData


class CollectionService:
    _lock = threading.Lock()

    def __init__(self):
        self.file_path = Path(__file__).resolve().parents[2] / "data" / "collections.json"

    def create_collection(
        self,
        collection: CollectionCreate,
    ) -> CollectionData:

        new_collection = CollectionData(
            id=str(uuid4()),
            name=collection.name,
            description=collection.description,
            created_at=datetime.now(),
        )

        collections = self.get_collections()

        collections.append(new_collection)

        self._save(collections)

        return new_collection

    def get_collections(self) -> list[CollectionData]:

        if not self.file_path.exists():
            return []

        with open(self.file_path, "r") as f:
            data = json.load(f)

        return [CollectionData(**item) for item in data]

    def _save(
        self,
        collections: list[CollectionData],
    ):

        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.file_path.with_suffix(".tmp")
        with self._lock, open(temp_path, "w", encoding="utf-8") as file:
            json.dump(
                [collection.model_dump(mode="json") for collection in collections],
                file,
                indent=4,
            )
        temp_path.replace(self.file_path)
