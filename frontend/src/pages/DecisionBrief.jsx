import { ClipboardCheck } from "lucide-react";
import { useState } from "react";

import { api } from "../api/client.js";
import AnswerRenderer from "../components/AnswerRenderer.jsx";
import LoadingState from "../components/LoadingState.jsx";

export default function DecisionBrief() {
  const [topic, setTopic] = useState("Should we approve a vendor before missing security evidence is collected?");
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function generate() {
    setLoading(true);
    setError("");
    try {
      setResponse(await api.decisionBrief({ topic, k: 8 }));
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
          <p className="eyebrow">Decision Support</p>
          <h2>Decision Brief Generator</h2>
        </div>
      </div>
      <div className="surface query-stack">
        <textarea value={topic} onChange={(event) => setTopic(event.target.value)} />
        <button className="primary-button" onClick={generate} disabled={loading} type="button">
          <ClipboardCheck size={18} />
          Generate
        </button>
      </div>
      {loading ? <LoadingState label="Generating brief" /> : null}
      {error ? <div className="alert">{error}</div> : null}
      {response ? (
        <section className="surface answer">
          <AnswerRenderer text={response.answer} />
        </section>
      ) : null}
    </section>
  );
}
