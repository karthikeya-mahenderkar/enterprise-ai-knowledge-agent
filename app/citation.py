from app.schemas import DocumentChunk, RetrievedChunk


def format_citation(chunk: DocumentChunk) -> str:
    if chunk.page_number:
        return (
            f"[Source: {chunk.document_name}, page {chunk.page_number}, "
            f"chunk {chunk.chunk_id}]"
        )
    return f"[Source: {chunk.document_name}, chunk {chunk.chunk_id}]"


def unique_citations(chunks: list[RetrievedChunk]) -> list[str]:
    citations: list[str] = []
    seen: set[str] = set()
    for chunk in chunks:
        if chunk.citation not in seen:
            citations.append(chunk.citation)
            seen.add(chunk.citation)
    return citations
