import re

from app.citation import unique_citations
from app.gemini_client import GeminiClient, GeminiGenerationError
from app.schemas import RetrievedChunk
from app.vector_store import ChromaVectorStore


class RAGToolService:
    def __init__(
        self,
        vector_store: ChromaVectorStore,
        gemini_client: GeminiClient | None = None,
    ) -> None:
        self.vector_store = vector_store
        self.gemini_client = gemini_client or GeminiClient()

    def retrieve_documents(
        self,
        query: str,
        k: int = 5,
        document_names: list[str] | None = None,
    ) -> tuple[str, list[RetrievedChunk]]:
        chunks = self.vector_store.search(query=query, k=k, document_names=document_names)
        if not chunks:
            return "The retrieved evidence is insufficient to answer the request.", []
        return _format_retrieval_answer(chunks), chunks

    def answer_question(self, query: str, k: int = 5) -> tuple[str, list[RetrievedChunk]]:
        chunks = self.vector_store.search(query=query, k=k)
        prompt = _build_grounded_prompt(
            task="Answer the business question.",
            user_request=query,
            chunks=chunks,
        )
        return _generate_or_fallback(self.gemini_client, prompt, chunks, "Answer"), chunks

    def summarize_document(
        self,
        document_name: str,
        query: str | None = None,
        k: int = 8,
    ) -> tuple[str, list[RetrievedChunk]]:
        search_query = query or f"Summarize the key points, requirements, risks, and actions in {document_name}."
        chunks = self.vector_store.search(
            query=search_query,
            k=k,
            document_names=[document_name],
        )
        prompt = _build_grounded_prompt(
            task="Summarize the selected document for a business reader.",
            user_request=search_query,
            chunks=chunks,
        )
        return _generate_or_fallback(self.gemini_client, prompt, chunks, "Summary"), chunks

    def compare_documents(
        self,
        document_names: list[str],
        query: str | None = None,
        k: int = 8,
    ) -> tuple[str, list[RetrievedChunk]]:
        search_query = query or (
            "Compare these documents. Identify common themes, differences, risks, "
            "requirements, and recommended follow-up."
        )
        chunks = self.vector_store.search(
            query=search_query,
            k=k,
            document_names=document_names,
        )
        prompt = _build_grounded_prompt(
            task="Compare the selected documents using only the evidence.",
            user_request=search_query,
            chunks=chunks,
        )
        return _generate_or_fallback(self.gemini_client, prompt, chunks, "Comparison"), chunks

    def extract_action_items(self, query: str, k: int = 8) -> tuple[str, list[RetrievedChunk]]:
        chunks = self.vector_store.search(query=query, k=k)
        prompt = _build_grounded_prompt(
            task=(
                "Extract action items, owners if stated, risks, requirements, "
                "deadlines, and next steps."
            ),
            user_request=query,
            chunks=chunks,
        )
        return _generate_or_fallback(self.gemini_client, prompt, chunks, "Action Items"), chunks

    def generate_decision_brief(self, topic: str, k: int = 8) -> tuple[str, list[RetrievedChunk]]:
        chunks = self.vector_store.search(query=topic, k=k)
        prompt = _build_grounded_prompt(
            task=(
                "Generate a structured decision brief with: Context, Evidence, "
                "Options, Risks, Recommendation, Open Questions, and Citations."
            ),
            user_request=topic,
            chunks=chunks,
        )
        return _generate_or_fallback(self.gemini_client, prompt, chunks, "Decision Brief"), chunks

    def cite_sources(self, chunks: list[RetrievedChunk]) -> list[str]:
        return unique_citations(chunks)


def _format_retrieval_answer(chunks: list[RetrievedChunk]) -> str:
    lines = ["Retrieved evidence:"]
    for chunk in chunks:
        snippet = chunk.chunk_text[:350]
        lines.append(f"- {snippet} {chunk.citation}")
    return "\n".join(lines)


def _build_grounded_prompt(
    task: str,
    user_request: str,
    chunks: list[RetrievedChunk],
) -> str:
    if not chunks:
        return (
            "The retrieved evidence is insufficient. Tell the user that the evidence "
            "is insufficient and do not invent unsupported facts."
        )

    evidence_blocks = []
    for chunk in chunks:
        evidence_blocks.append(
            f"{chunk.citation}\n"
            f"Document: {chunk.document_name}\n"
            f"Evidence: {chunk.chunk_text}"
        )

    evidence = "\n\n".join(evidence_blocks)
    return f"""
You are an enterprise knowledge RAG agent.

Task:
{task}

User request:
{user_request}

Rules:
- Use only the provided evidence.
- If the evidence is insufficient, say that clearly.
- Write for a busy business stakeholder.
- Keep the answer concise, direct, and easy to scan.
- Use short sections with Markdown headings.
- Prefer this structure unless the task asks for another format:
  ## Answer
  ## Key Evidence
  ## Caveats
  ## Sources
- Cite important claims with the exact source citation shown in the evidence.
- Copy citations exactly, including the "[Source:" prefix.
- Use compact citations at the end of a sentence or bullet.
- Do not attach more than two citations to one sentence unless necessary.
- Do not invent facts, page numbers, owners, deadlines, or requirements.
- Keep reasoning grounded in evidence and avoid internal chain-of-thought.

Evidence:
{evidence}

Answer in English.
""".strip()


def _normalize_answer_citations(answer: str) -> str:
    pattern = r"\[(?!Source:)([^\[\]]+\.(?:md|txt|pdf), chunk [^\[\]]+)\]"
    return re.sub(pattern, r"[Source: \1]", answer)


def _generate_or_fallback(
    gemini_client: GeminiClient,
    prompt: str,
    chunks: list[RetrievedChunk],
    heading: str,
) -> str:
    try:
        return _normalize_answer_citations(gemini_client.generate(prompt))
    except GeminiGenerationError as exc:
        return _build_local_fallback_answer(exc.user_message, chunks, heading)


def _build_local_fallback_answer(
    reason: str,
    chunks: list[RetrievedChunk],
    heading: str,
) -> str:
    if not chunks:
        return (
            f"## {heading}\n"
            "The retrieved evidence is insufficient to answer this request.\n\n"
            "## System Note\n"
            f"{reason}"
        )

    lines = [
        f"## {heading}",
        reason,
        "",
        "## Evidence Snapshot",
    ]

    for chunk in chunks[:5]:
        snippet = _first_sentence(chunk.chunk_text)
        lines.append(f"- {snippet} {chunk.citation}")

    lines.extend(
        [
            "",
            "## Caveats",
            "This fallback is extractive and based only on retrieved chunks. Retry later for a Gemini-generated synthesis.",
            "",
            "## Sources",
        ]
    )
    lines.extend(f"- {citation}" for citation in unique_citations(chunks[:5]))
    return "\n".join(lines)


def _first_sentence(text: str, max_chars: int = 220) -> str:
    normalized = " ".join(text.split())
    sentence_match = re.search(r"(.+?[.!?])\s", normalized)
    snippet = sentence_match.group(1) if sentence_match else normalized
    if len(snippet) > max_chars:
        return snippet[: max_chars - 3].rstrip() + "..."
    return snippet
