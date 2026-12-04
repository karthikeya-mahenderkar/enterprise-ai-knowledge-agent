from pathlib import Path

from app.chunking import build_document_id, chunk_document
from app.database import SQLiteStore
from app.schemas import ExtractedDocument, ExtractedPage


def test_sqlite_store_persists_documents_chunks_and_logs(tmp_path: Path) -> None:
    store = SQLiteStore(tmp_path / "test.db")
    document = ExtractedDocument(
        document_name="policy.md",
        source_path=tmp_path / "policy.md",
        document_type="markdown",
        pages=[ExtractedPage(text="Security review is required for vendors.")],
    )
    document_id = build_document_id(document)
    chunks = chunk_document(document)

    store.upsert_document(document, document_id)
    store.upsert_chunks(chunks)
    store.log_query(
        user_query="What is required?",
        selected_tool="retrieve_documents",
        retrieved_chunk_ids=[chunks[0].chunk_id],
        answer="Security review is required.",
        latency_ms=12,
    )

    documents = store.list_documents()
    logs = store.recent_logs()

    assert documents[0].document_name == "policy.md"
    assert logs[0].selected_tool == "retrieve_documents"
    assert chunks[0].chunk_id in logs[0].retrieved_chunk_ids
