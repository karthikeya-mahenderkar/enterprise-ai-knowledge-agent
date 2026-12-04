from app.evaluation import citation_coverage, has_unsupported_answer, retrieval_precision_at_k
from app.schemas import RetrievedChunk


def _chunk(document_name: str) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id="doc-0001",
        document_id="doc",
        document_name=document_name,
        source_path=f"data/sample_docs/{document_name}",
        page_number=None,
        chunk_text="Evidence text",
        token_count=2,
        score=0.9,
        citation=f"[Source: {document_name}, chunk doc-0001]",
    )


def test_retrieval_precision_at_k() -> None:
    chunks = [_chunk("vendor_security_policy.md"), _chunk("support_escalation_notes.txt")]

    assert retrieval_precision_at_k(chunks, "vendor_security", k=2) == 0.5


def test_citation_coverage() -> None:
    chunks = [_chunk("vendor_security_policy.md")]
    answer = "Use this evidence. [Source: vendor_security_policy.md, chunk doc-0001]"

    assert citation_coverage(answer, chunks) == 1.0


def test_has_unsupported_answer_flags_uncited_answer() -> None:
    assert has_unsupported_answer("The vendor is approved.") is True
    assert has_unsupported_answer("Insufficient evidence.") is False
