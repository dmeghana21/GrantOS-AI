from pydantic import BaseModel
from typing import List, Optional


class DocumentMeta(BaseModel):
    id: str
    organization_id: str
    filename: str
    path: Optional[str]


class UploadResponse(BaseModel):
    document_id: str
    status: str
    message: Optional[str]


class QueryRequest(BaseModel):
    organization_id: str
    question: str


class Citation(BaseModel):
    document_id: str
    filename: str
    page_number: int
    chunk_index: int
    text: str


class QueryResponse(BaseModel):
    answer: str
    citations: List[dict]
