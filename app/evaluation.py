from app.schemas import RetrievedChunk


def retrieval_precision_at_k(
    retrieved_chunks: list[RetrievedChunk],
    expected_source: str,
    k: int = 5,
) -> float:
    if k <= 0:
        return 0.0
    top_k = retrieved_chunks[:k]
    if not top_k:
        return 0.0
    relevant = [
        chunk
        for chunk in top_k
        if expected_source.lower() in chunk.document_name.lower()
        or expected_source.lower() in chunk.source_path.lower()
    ]
    return len(relevant) / len(top_k)


def citation_coverage(answer: str, retrieved_chunks: list[RetrievedChunk]) -> float:
    if not retrieved_chunks:
        return 0.0
    cited = [chunk for chunk in retrieved_chunks if chunk.citation in answer]
    return len(cited) / len(retrieved_chunks)


def has_unsupported_answer(answer: str) -> bool:
    markers = [
        "i don't have enough evidence",
        "insufficient evidence",
        "not provided in the evidence",
    ]
    lowered = answer.lower()
    return not any(marker in lowered for marker in markers) and "[source:" not in lowered
