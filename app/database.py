import json
import sqlite3
import uuid
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path

from app.schemas import DocumentChunk, DocumentRecord, ExtractedDocument, QueryLogRecord


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SQLiteStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    document_id TEXT PRIMARY KEY,
                    document_name TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    document_type TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    document_id TEXT NOT NULL,
                    chunk_text TEXT NOT NULL,
                    page_number INTEGER,
                    token_count INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (document_id) REFERENCES documents(document_id)
                );

                CREATE TABLE IF NOT EXISTS query_logs (
                    query_id TEXT PRIMARY KEY,
                    user_query TEXT NOT NULL,
                    selected_tool TEXT NOT NULL,
                    retrieved_chunk_ids TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    latency_ms INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS evaluation_examples (
                    eval_id TEXT PRIMARY KEY,
                    question TEXT NOT NULL,
                    expected_source TEXT NOT NULL,
                    expected_answer_notes TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def upsert_document(self, document: ExtractedDocument, document_id: str) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO documents (
                    document_id, document_name, source_path, document_type, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(document_id) DO UPDATE SET
                    document_name = excluded.document_name,
                    source_path = excluded.source_path,
                    document_type = excluded.document_type
                """,
                (
                    document_id,
                    document.document_name,
                    str(document.source_path),
                    document.document_type,
                    utc_now(),
                ),
            )

    def upsert_chunks(self, chunks: Iterable[DocumentChunk]) -> None:
        rows = [
            (
                chunk.chunk_id,
                chunk.document_id,
                chunk.chunk_text,
                chunk.page_number,
                chunk.token_count,
                utc_now(),
            )
            for chunk in chunks
        ]
        with self.connect() as connection:
            connection.executemany(
                """
                INSERT INTO chunks (
                    chunk_id, document_id, chunk_text, page_number, token_count, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(chunk_id) DO UPDATE SET
                    chunk_text = excluded.chunk_text,
                    page_number = excluded.page_number,
                    token_count = excluded.token_count
                """,
                rows,
            )

    def list_documents(self) -> list[DocumentRecord]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT document_id, document_name, source_path, document_type, created_at
                FROM documents
                ORDER BY created_at DESC, document_name ASC
                """
            ).fetchall()
        return [DocumentRecord(**dict(row)) for row in rows]

    def log_query(
        self,
        user_query: str,
        selected_tool: str,
        retrieved_chunk_ids: list[str],
        answer: str,
        latency_ms: int,
    ) -> str:
        query_id = str(uuid.uuid4())
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO query_logs (
                    query_id, user_query, selected_tool, retrieved_chunk_ids,
                    answer, latency_ms, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    query_id,
                    user_query,
                    selected_tool,
                    json.dumps(retrieved_chunk_ids),
                    answer,
                    latency_ms,
                    utc_now(),
                ),
            )
        return query_id

    def recent_logs(self, limit: int = 20) -> list[QueryLogRecord]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT query_id, user_query, selected_tool, retrieved_chunk_ids,
                       answer, latency_ms, created_at
                FROM query_logs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [QueryLogRecord(**dict(row)) for row in rows]
