from pydantic import BaseModel
from typing import List

class ChatRequest(BaseModel):
    question: str

class Source(BaseModel):
    title: str
    url: str
    chunk_id: int | None = None

class ChatData(BaseModel):
    question: str
    answer: str
    sources: List[Source]