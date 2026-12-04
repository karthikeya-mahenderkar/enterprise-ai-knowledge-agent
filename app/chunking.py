import hashlib
from collections.abc import Iterable

from app.schemas import DocumentChunk, ExtractedDocument


def build_document_id(document: ExtractedDocument) -> str:
    key = f"{document.document_name}|{document.source_path}"
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:16]


def count_tokens(text: str) -> int:
    return len(text.split())


def chunk_document(
    document: ExtractedDocument,
    chunk_size: int = 220,
    chunk_overlap: int = 40,
) -> list[DocumentChunk]:
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    document_id = build_document_id(document)
    chunks: list[DocumentChunk] = []
    chunk_number = 1

    for page in document.pages:
        words = page.text.split()
        if not words:
            continue

        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_text = " ".join(words[start:end]).strip()
            if chunk_text:
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{document_id}-{chunk_number:04d}",
                        document_id=document_id,
                        document_name=document.document_name,
                        source_path=str(document.source_path),
                        page_number=page.page_number,
                        chunk_text=chunk_text,
                        token_count=count_tokens(chunk_text),
                    )
                )
                chunk_number += 1

            if end == len(words):
                break
            start = max(end - chunk_overlap, start + 1)

    return chunks


def chunk_documents(
    documents: Iterable[ExtractedDocument],
    chunk_size: int = 220,
    chunk_overlap: int = 40,
) -> list[DocumentChunk]:
    all_chunks: list[DocumentChunk] = []
    for document in documents:
        all_chunks.extend(chunk_document(document, chunk_size, chunk_overlap))
    return all_chunks
