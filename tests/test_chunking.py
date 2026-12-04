from pathlib import Path

from app.chunking import chunk_document
from app.schemas import ExtractedDocument, ExtractedPage


def test_chunk_document_creates_overlapping_chunks(tmp_path: Path) -> None:
    words = [f"word{i}" for i in range(12)]
    document = ExtractedDocument(
        document_name="sample.txt",
        source_path=tmp_path / "sample.txt",
        document_type="txt",
        pages=[ExtractedPage(text=" ".join(words))],
    )

    chunks = chunk_document(document, chunk_size=5, chunk_overlap=2)

    assert len(chunks) == 4
    assert chunks[0].chunk_text == "word0 word1 word2 word3 word4"
    assert chunks[1].chunk_text.startswith("word3 word4")
    assert chunks[0].document_name == "sample.txt"


def test_chunk_document_skips_empty_pages(tmp_path: Path) -> None:
    document = ExtractedDocument(
        document_name="empty.txt",
        source_path=tmp_path / "empty.txt",
        document_type="txt",
        pages=[ExtractedPage(text="   ")],
    )

    assert chunk_document(document) == []
