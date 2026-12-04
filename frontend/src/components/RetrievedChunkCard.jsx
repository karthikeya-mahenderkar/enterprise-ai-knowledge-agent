import SourceCitation from "./SourceCitation.jsx";

export default function RetrievedChunkCard({ chunk }) {
  return (
    <article className="result-item">
      <div className="result-topline">
        <strong>{chunk.document_name}</strong>
        {chunk.score !== null && chunk.score !== undefined ? (
          <span className="score">score {chunk.score.toFixed(3)}</span>
        ) : null}
      </div>
      <p>{chunk.chunk_text}</p>
      <SourceCitation citation={chunk.citation} />
    </article>
  );
}
