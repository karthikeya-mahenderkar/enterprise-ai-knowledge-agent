from pathlib import Path

from pydantic import BaseModel, Field


class ExtractedPage(BaseModel):
    page_number: int | None = None
    text: str


class ExtractedDocument(BaseModel):
    document_name: str
    source_path: Path
    document_type: str
    pages: list[ExtractedPage] = Field(default_factory=list)

    @property
    def full_text(self) -> str:
        return "\n\n".join(page.text for page in self.pages if page.text.strip())


class IngestionSummary(BaseModel):
    source_dir: Path
    total_files: int
    successful: int
    failed: int
    documents: list[ExtractedDocument] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class DocumentChunk(BaseModel):
    chunk_id: str
    document_id: str
    document_name: str
    source_path: str
    page_number: int | None = None
    chunk_text: str
    token_count: int


class RetrievedChunk(DocumentChunk):
    score: float | None = None
    citation: str


class IngestRequest(BaseModel):
    source_dir: str | None = None


class IngestResponse(BaseModel):
    message: str
    documents_ingested: int
    chunks_indexed: int
    errors: list[str] = Field(default_factory=list)


class DocumentRecord(BaseModel):
    document_id: str
    document_name: str
    source_path: str
    document_type: str
    created_at: str


class SearchRequest(BaseModel):
    query: str
    k: int = 5
    document_names: list[str] | None = None


class SearchResponse(BaseModel):
    query: str
    results: list[RetrievedChunk]


class AskRequest(BaseModel):
    query: str
    k: int = 5


class AgentResponse(BaseModel):
    query: str
    selected_tool: str
    answer: str
    citations: list[str] = Field(default_factory=list)
    retrieved_chunks: list[RetrievedChunk] = Field(default_factory=list)
    latency_ms: int


class SummarizeRequest(BaseModel):
    document_name: str
    query: str | None = None
    k: int = 8


class CompareRequest(BaseModel):
    document_names: list[str]
    query: str | None = None
    k: int = 8


class DecisionBriefRequest(BaseModel):
    topic: str
    k: int = 8


class QueryLogRecord(BaseModel):
    query_id: str
    user_query: str
    selected_tool: str
    retrieved_chunk_ids: str
    answer: str
    latency_ms: int
    created_at: str
