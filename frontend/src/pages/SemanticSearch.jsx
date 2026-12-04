import { Search } from "lucide-react";
import { useState } from "react";

import { api } from "../api/client.js";
import LoadingState from "../components/LoadingState.jsx";
import RetrievedChunkCard from "../components/RetrievedChunkCard.jsx";

export default function SemanticSearch() {
  const [query, setQuery] = useState("What is required before vendors receive production data?");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function search() {
    setLoading(true);
    setError("");
    try {
      const response = await api.search({ query, k: 5 });
      setResults(response.results);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">Retrieval</p>
          <h2>Semantic Search</h2>
        </div>
      </div>
      <div className="surface query-row">
        <input value={query} onChange={(event) => setQuery(event.target.value)} />
        <button className="primary-button" onClick={search} disabled={loading} type="button">
          <Search size={18} />
          Search
        </button>
      </div>
      {loading ? <LoadingState label="Searching" /> : null}
      {error ? <div className="alert">{error}</div> : null}
      <div className="result-list">
        {results.map((chunk) => (
          <RetrievedChunkCard chunk={chunk} key={chunk.chunk_id} />
        ))}
      </div>
    </section>
  );
}
