from pathlib import Path

import chromadb

from app.citation import format_citation
from app.embeddings import LocalEmbeddingModel, get_embedding_model
from app.schemas import DocumentChunk, RetrievedChunk


class ChromaVectorStore:
    def __init__(
        self,
        chroma_path: Path,
        embedding_model: LocalEmbeddingModel | None = None,
        collection_name: str = "enterprise_knowledge_chunks",
    ) -> None:
        self.chroma_path = chroma_path
        self.chroma_path.mkdir(parents=True, exist_ok=True)
        self.embedding_model = embedding_model or get_embedding_model()
        self.client = chromadb.PersistentClient(path=str(self.chroma_path))
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def add_chunks(self, chunks: list[DocumentChunk]) -> int:
        if not chunks:
            return 0

        embeddings = self.embedding_model.encode([chunk.chunk_text for chunk in chunks])
        self.collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=[chunk.chunk_text for chunk in chunks],
            embeddings=embeddings,
            metadatas=[_metadata_from_chunk(chunk) for chunk in chunks],
        )
        return len(chunks)

    def search(
        self,
        query: str,
        k: int = 5,
        document_names: list[str] | None = None,
    ) -> list[RetrievedChunk]:
        query_embedding = self.embedding_model.encode([query])[0]
        where = None
        if document_names:
            where = {"document_name": {"$in": document_names}}

        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=max(k, 1),
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        chunks: list[RetrievedChunk] = []
        for text, metadata, distance in zip(documents, metadatas, distances, strict=False):
            chunk = _chunk_from_metadata(metadata, text, distance)
            chunks.append(chunk)
        return chunks


def _metadata_from_chunk(chunk: DocumentChunk) -> dict[str, str | int]:
    return {
        "chunk_id": chunk.chunk_id,
        "document_id": chunk.document_id,
        "document_name": chunk.document_name,
        "source_path": chunk.source_path,
        "page_number": chunk.page_number if chunk.page_number is not None else -1,
        "token_count": chunk.token_count,
    }


def _chunk_from_metadata(
    metadata: dict,
    chunk_text: str,
    distance: float | None,
) -> RetrievedChunk:
    page_number = metadata.get("page_number")
    normalized_page_number = None if page_number in (None, -1) else int(page_number)
    base_chunk = DocumentChunk(
        chunk_id=str(metadata["chunk_id"]),
        document_id=str(metadata["document_id"]),
        document_name=str(metadata["document_name"]),
        source_path=str(metadata["source_path"]),
        page_number=normalized_page_number,
        chunk_text=chunk_text,
        token_count=int(metadata.get("token_count", 0)),
    )
    score = None if distance is None else 1 / (1 + float(distance))
    return RetrievedChunk(
        **base_chunk.model_dump(),
        score=score,
        citation=format_citation(base_chunk),
    )
