import { GitCompare } from "lucide-react";
import { useState } from "react";

import { api } from "../api/client.js";
import AnswerRenderer from "../components/AnswerRenderer.jsx";
import LoadingState from "../components/LoadingState.jsx";

export default function DocumentComparison() {
  const [documents, setDocuments] = useState("vendor_security_policy.md, support_escalation_notes.txt");
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function compare() {
    setLoading(true);
    setError("");
    try {
      const documentNames = documents
        .split(",")
        .map((name) => name.trim())
        .filter(Boolean);
      setResponse(await api.compare({ document_names: documentNames, k: 8 }));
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
          <p className="eyebrow">Analysis</p>
          <h2>Document Comparison</h2>
        </div>
      </div>
      <div className="surface query-row">
        <input value={documents} onChange={(event) => setDocuments(event.target.value)} />
        <button className="primary-button" onClick={compare} disabled={loading} type="button">
          <GitCompare size={18} />
          Compare
        </button>
      </div>
      {loading ? <LoadingState label="Comparing" /> : null}
      {error ? <div className="alert">{error}</div> : null}
      {response ? (
        <section className="surface answer">
          <AnswerRenderer text={response.answer} />
        </section>
      ) : null}
    </section>
  );
}
