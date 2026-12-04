from pathlib import Path

from pypdf import PdfReader

from app.schemas import ExtractedDocument, ExtractedPage, IngestionSummary

SUPPORTED_DOCUMENT_TYPES = {
    ".pdf": "pdf",
    ".txt": "txt",
    ".md": "markdown",
    ".markdown": "markdown",
}


class DocumentExtractionError(Exception):
    """Raised when a document cannot be extracted for ingestion."""


def get_document_type(path: Path) -> str:
    extension = path.suffix.lower()
    document_type = SUPPORTED_DOCUMENT_TYPES.get(extension)
    if not document_type:
        supported = ", ".join(sorted(SUPPORTED_DOCUMENT_TYPES))
        raise DocumentExtractionError(
            f"Unsupported file type '{extension}' for {path.name}. Supported: {supported}"
        )
    return document_type


def extract_document(path: Path) -> ExtractedDocument:
    source_path = path.resolve()
    if not source_path.exists():
        raise DocumentExtractionError(f"File not found: {source_path}")
    if not source_path.is_file():
        raise DocumentExtractionError(f"Path is not a file: {source_path}")

    document_type = get_document_type(source_path)
    if document_type == "pdf":
        pages = _extract_pdf_pages(source_path)
    else:
        pages = _extract_text_pages(source_path)

    return ExtractedDocument(
        document_name=source_path.name,
        source_path=source_path,
        document_type=document_type,
        pages=pages,
    )


def ingest_directory(source_dir: Path) -> IngestionSummary:
    resolved_dir = source_dir.resolve()
    if not resolved_dir.exists():
        raise DocumentExtractionError(f"Directory not found: {resolved_dir}")
    if not resolved_dir.is_dir():
        raise DocumentExtractionError(f"Path is not a directory: {resolved_dir}")

    files = [
        path
        for path in sorted(resolved_dir.rglob("*"))
        if path.is_file() and path.suffix.lower() in SUPPORTED_DOCUMENT_TYPES
    ]

    documents: list[ExtractedDocument] = []
    errors: list[str] = []

    for file_path in files:
        try:
            documents.append(extract_document(file_path))
        except DocumentExtractionError as exc:
            errors.append(str(exc))

    return IngestionSummary(
        source_dir=resolved_dir,
        total_files=len(files),
        successful=len(documents),
        failed=len(errors),
        documents=documents,
        errors=errors,
    )


def _extract_pdf_pages(path: Path) -> list[ExtractedPage]:
    try:
        reader = PdfReader(str(path))
    except Exception as exc:
        raise DocumentExtractionError(f"Could not read PDF {path.name}: {exc}") from exc

    pages: list[ExtractedPage] = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(ExtractedPage(page_number=index, text=text.strip()))
    return pages


def _extract_text_pages(path: Path) -> list[ExtractedPage]:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise DocumentExtractionError(f"Could not read text file {path.name}: {exc}") from exc

    return [ExtractedPage(page_number=None, text=text.strip())]
