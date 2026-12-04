from pathlib import Path

import pytest

from app.ingestion import DocumentExtractionError, extract_document, ingest_directory


def test_extract_txt_document(tmp_path: Path) -> None:
    document_path = tmp_path / "notes.txt"
    document_path.write_text("A useful business note.", encoding="utf-8")

    document = extract_document(document_path)

    assert document.document_name == "notes.txt"
    assert document.document_type == "txt"
    assert document.pages[0].text == "A useful business note."
    assert document.pages[0].page_number is None


def test_extract_markdown_document(tmp_path: Path) -> None:
    document_path = tmp_path / "policy.md"
    document_path.write_text("# Policy\n\nReview vendors yearly.", encoding="utf-8")

    document = extract_document(document_path)

    assert document.document_type == "markdown"
    assert "Review vendors yearly." in document.full_text


def test_unsupported_document_type_raises(tmp_path: Path) -> None:
    document_path = tmp_path / "image.png"
    document_path.write_text("not a document", encoding="utf-8")

    with pytest.raises(DocumentExtractionError):
        extract_document(document_path)


def test_ingest_directory_reads_supported_files_only(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("Alpha", encoding="utf-8")
    (tmp_path / "b.md").write_text("Beta", encoding="utf-8")
    (tmp_path / "ignore.csv").write_text("Gamma", encoding="utf-8")

    summary = ingest_directory(tmp_path)

    assert summary.total_files == 2
    assert summary.successful == 2
    assert summary.failed == 0
    assert {doc.document_name for doc in summary.documents} == {"a.txt", "b.md"}
