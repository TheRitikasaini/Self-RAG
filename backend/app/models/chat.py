from pydantic import BaseModel, Field
from typing import List

class ChatRequest(BaseModel):
    question: str = Field(
        min_length=2,
        max_length=2_000,
        description="The question to answer from the knowledge base.",
    )
    knowledge_base_id: str = Field(
        min_length=8,
        max_length=80,
        pattern=r"^kb_[a-z0-9]+$",
        description="The user-created knowledge base to search.",
    )

class Source(BaseModel):
    title: str
    url: str
    chunk_id: int | None = None

class ChatData(BaseModel):
    question: str
    answer: str
    sources: List[Source]
