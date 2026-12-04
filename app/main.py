from functools import lru_cache
from pathlib import Path
from time import perf_counter

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.agent_graph import LangGraphRAGAgent
from app.chunking import build_document_id, chunk_document
from app.config import get_settings
from app.database import SQLiteStore
from app.ingestion import DocumentExtractionError, ingest_directory
from app.rag_tools import RAGToolService
from app.schemas import (
    AgentResponse,
    AskRequest,
    CompareRequest,
    DecisionBriefRequest,
    DocumentRecord,
    IngestRequest,
    IngestResponse,
    QueryLogRecord,
    SearchRequest,
    SearchResponse,
    SummarizeRequest,
)
from app.vector_store import ChromaVectorStore

app = FastAPI(
    title="Enterprise AI Knowledge Agent",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str | bool]:
    settings = get_settings()
    return {
        "status": "ok",
        "app_env": settings.app_env,
        "gemini_configured": settings.gemini_ready,
    }


@app.post("/ingest", response_model=IngestResponse)
def ingest_documents(request: IngestRequest) -> IngestResponse:
    settings = get_settings()
    source_dir = Path(request.source_dir) if request.source_dir else settings.raw_docs_path

    try:
        summary = ingest_directory(source_dir)
    except DocumentExtractionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    db = get_database()
    vector_store = get_vector_store()
    all_chunks = []

    for document in summary.documents:
        document_id = build_document_id(document)
        chunks = chunk_document(document)
        db.upsert_document(document, document_id)
        db.upsert_chunks(chunks)
        all_chunks.extend(chunks)

    try:
        indexed_count = vector_store.add_chunks(all_chunks)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Documents were extracted, but vector indexing failed: {exc}",
        ) from exc

    return IngestResponse(
        message="Ingestion completed.",
        documents_ingested=summary.successful,
        chunks_indexed=indexed_count,
        errors=summary.errors,
    )


@app.get("/documents", response_model=list[DocumentRecord])
def list_documents() -> list[DocumentRecord]:
    return get_database().list_documents()


@app.post("/search", response_model=SearchResponse)
def semantic_search(request: SearchRequest) -> SearchResponse:
    try:
        results = get_vector_store().search(
            query=request.query,
            k=request.k,
            document_names=request.document_names,
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Search failed: {exc}") from exc
    return SearchResponse(query=request.query, results=results)


@app.post("/ask", response_model=AgentResponse)
def ask_agent(request: AskRequest) -> AgentResponse:
    started = perf_counter()
    try:
        state = get_agent().invoke(query=request.query, k=request.k)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Agent failed: {exc}") from exc

    latency_ms = int((perf_counter() - started) * 1000)
    retrieved_chunks = state.get("retrieved_chunks", [])
    selected_tool = state.get("selected_tool", "retrieve_documents")
    answer = state.get("answer", "")
    citations = state.get("citations", [])

    get_database().log_query(
        user_query=request.query,
        selected_tool=selected_tool,
        retrieved_chunk_ids=[chunk.chunk_id for chunk in retrieved_chunks],
        answer=answer,
        latency_ms=latency_ms,
    )

    return AgentResponse(
        query=request.query,
        selected_tool=selected_tool,
        answer=answer,
        citations=citations,
        retrieved_chunks=retrieved_chunks,
        latency_ms=latency_ms,
    )


@app.post("/summarize", response_model=AgentResponse)
def summarize_document(request: SummarizeRequest) -> AgentResponse:
    started = perf_counter()
    answer, chunks = get_rag_tools().summarize_document(
        document_name=request.document_name,
        query=request.query,
        k=request.k,
    )
    return _tool_response(
        query=request.query or request.document_name,
        selected_tool="summarize_document",
        answer=answer,
        chunks=chunks,
        latency_ms=int((perf_counter() - started) * 1000),
    )


@app.post("/compare", response_model=AgentResponse)
def compare_documents(request: CompareRequest) -> AgentResponse:
    started = perf_counter()
    answer, chunks = get_rag_tools().compare_documents(
        document_names=request.document_names,
        query=request.query,
        k=request.k,
    )
    return _tool_response(
        query=request.query or ", ".join(request.document_names),
        selected_tool="compare_documents",
        answer=answer,
        chunks=chunks,
        latency_ms=int((perf_counter() - started) * 1000),
    )


@app.post("/decision-brief", response_model=AgentResponse)
def decision_brief(request: DecisionBriefRequest) -> AgentResponse:
    started = perf_counter()
    answer, chunks = get_rag_tools().generate_decision_brief(topic=request.topic, k=request.k)
    return _tool_response(
        query=request.topic,
        selected_tool="generate_decision_brief",
        answer=answer,
        chunks=chunks,
        latency_ms=int((perf_counter() - started) * 1000),
    )


@app.get("/logs", response_model=list[QueryLogRecord])
def recent_logs(limit: int = 20) -> list[QueryLogRecord]:
    return get_database().recent_logs(limit=limit)


@lru_cache
def get_database() -> SQLiteStore:
    settings = get_settings()
    return SQLiteStore(settings.sqlite_db_path)


@lru_cache
def get_vector_store() -> ChromaVectorStore:
    settings = get_settings()
    return ChromaVectorStore(settings.chroma_path)


@lru_cache
def get_rag_tools() -> RAGToolService:
    return RAGToolService(vector_store=get_vector_store())


@lru_cache
def get_agent() -> LangGraphRAGAgent:
    return LangGraphRAGAgent(tools=get_rag_tools())


def _tool_response(
    query: str,
    selected_tool: str,
    answer: str,
    chunks,
    latency_ms: int,
) -> AgentResponse:
    citations = get_rag_tools().cite_sources(chunks)
    get_database().log_query(
        user_query=query,
        selected_tool=selected_tool,
        retrieved_chunk_ids=[chunk.chunk_id for chunk in chunks],
        answer=answer,
        latency_ms=latency_ms,
    )
    return AgentResponse(
        query=query,
        selected_tool=selected_tool,
        answer=answer,
        citations=citations,
        retrieved_chunks=chunks,
        latency_ms=latency_ms,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8002, reload=True)
