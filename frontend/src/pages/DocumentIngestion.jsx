import { DatabaseZap } from "lucide-react";
import { useState } from "react";

import { api } from "../api/client.js";
import LoadingState from "../components/LoadingState.jsx";

export default function DocumentIngestion() {
  const [sourceDir, setSourceDir] = useState("data/sample_docs");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function ingest() {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      setResult(await api.ingest(sourceDir));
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
          <p className="eyebrow">Documents</p>
          <h2>Document Ingestion</h2>
        </div>
      </div>
      <div className="surface form-surface">
        <label>
          Source folder
          <input value={sourceDir} onChange={(event) => setSourceDir(event.target.value)} />
        </label>
        <button className="primary-button" onClick={ingest} disabled={loading} type="button">
          <DatabaseZap size={18} />
          Ingest
        </button>
      </div>
      {loading ? <LoadingState label="Indexing documents" /> : null}
      {error ? <div className="alert">{error}</div> : null}
      {result ? (
        <section className="surface">
          <h3>{result.message}</h3>
          <div className="metric-grid compact">
            <div className="metric">
              <span>Documents</span>
              <strong>{result.documents_ingested}</strong>
            </div>
            <div className="metric">
              <span>Chunks</span>
              <strong>{result.chunks_indexed}</strong>
            </div>
            <div className="metric">
              <span>Errors</span>
              <strong>{result.errors.length}</strong>
            </div>
          </div>
        </section>
      ) : null}
    </section>
  );
}
