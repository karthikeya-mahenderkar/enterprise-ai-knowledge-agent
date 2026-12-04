import { FileText } from "lucide-react";
import { useState } from "react";

import { api } from "../api/client.js";
import AnswerRenderer from "../components/AnswerRenderer.jsx";
import LoadingState from "../components/LoadingState.jsx";

export default function DocumentSummary() {
  const [documentName, setDocumentName] = useState("vendor_security_policy.md");
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function summarize() {
    setLoading(true);
    setError("");
    try {
      setResponse(await api.summarize({ document_name: documentName, k: 8 }));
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
          <h2>Document Summary</h2>
        </div>
      </div>
      <div className="surface query-row">
        <input value={documentName} onChange={(event) => setDocumentName(event.target.value)} />
        <button className="primary-button" onClick={summarize} disabled={loading} type="button">
          <FileText size={18} />
          Summarize
        </button>
      </div>
      {loading ? <LoadingState label="Summarizing" /> : null}
      {error ? <div className="alert">{error}</div> : null}
      {response ? (
        <section className="surface answer">
          <AnswerRenderer text={response.answer} />
        </section>
      ) : null}
    </section>
  );
}
