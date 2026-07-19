from datetime import datetime
import ipaddress

from pydantic import BaseModel, Field, HttpUrl, field_validator


class DocumentLinksRequest(BaseModel):
    urls: list[HttpUrl] = Field(min_length=1, max_length=5)

    @field_validator("urls")
    @classmethod
    def validate_public_urls(cls, urls: list[HttpUrl]) -> list[HttpUrl]:
        unique_urls: set[str] = set()
        for url in urls:
            host = url.host or ""
            if host in {"localhost", "0.0.0.0", "::1"} or host.endswith(".local"):
                raise ValueError("Links must point to public web pages.")
            try:
                address = ipaddress.ip_address(host)
                if address.is_private or address.is_loopback or address.is_link_local:
                    raise ValueError("Links must point to public web pages.")
            except ValueError as exc:
                if "public web pages" in str(exc):
                    raise
            unique_urls.add(str(url))
        if len(unique_urls) != len(urls):
            raise ValueError("Each link must be unique.")
        return urls


class KnowledgeBaseData(BaseModel):
    id: str
    source_urls: list[str]
    document_count: int
    created_at: datetime
