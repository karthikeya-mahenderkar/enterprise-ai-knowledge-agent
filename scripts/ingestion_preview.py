import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import get_settings
from app.ingestion import DocumentExtractionError, ingest_directory


def main() -> None:
    parser = argparse.ArgumentParser(description="Preview local document extraction.")
    parser.add_argument(
        "--source-dir",
        type=Path,
        default=None,
        help="Folder containing PDF, TXT, Markdown files.",
    )
    args = parser.parse_args()

    settings = get_settings()
    source_dir = args.source_dir or settings.raw_docs_path

    try:
        summary = ingest_directory(source_dir)
    except DocumentExtractionError as exc:
        print(f"Ingestion failed: {exc}")
        return

    print(f"Source directory: {summary.source_dir}")
    print(f"Files found: {summary.total_files}")
    print(f"Successful: {summary.successful}")
    print(f"Failed: {summary.failed}")

    for document in summary.documents:
        text_preview = document.full_text[:220].replace("\n", " ")
        print(
            f"- {document.document_name} "
            f"({document.document_type}, pages={len(document.pages)}): {text_preview}"
        )

    for error in summary.errors:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
