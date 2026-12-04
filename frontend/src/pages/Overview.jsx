import { RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";

import { api } from "../api/client.js";
import LoadingState from "../components/LoadingState.jsx";

export default function Overview() {
  const [health, setHealth] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [logs, setLogs] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function refresh() {
    setLoading(true);
    setError("");
    try {
      const [healthResult, docsResult, logsResult] = await Promise.all([
        api.health(),
        api.documents(),
        api.logs(),
      ]);
      setHealth(healthResult);
      setDocuments(docsResult);
      setLogs(logsResult);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  return (
    <section className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">System</p>
          <h2>Overview</h2>
        </div>
        <button className="icon-button text-button" onClick={refresh} type="button">
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>

      {error ? <div className="alert">{error}</div> : null}
      {loading ? <LoadingState label="Refreshing" /> : null}

      <div className="metric-grid">
        <div className="metric">
          <span>API</span>
          <strong>{health?.status || "unknown"}</strong>
        </div>
        <div className="metric">
          <span>Gemini</span>
          <strong>{health?.gemini_configured ? "configured" : "missing key"}</strong>
        </div>
        <div className="metric">
          <span>Documents</span>
          <strong>{documents.length}</strong>
        </div>
        <div className="metric">
          <span>Recent logs</span>
          <strong>{logs.length}</strong>
        </div>
      </div>

      <div className="two-column">
        <section className="surface">
          <h3>Documents</h3>
          <div className="table-list">
            {documents.map((doc) => (
              <div className="table-row" key={doc.document_id}>
                <span>{doc.document_name}</span>
                <small>{doc.document_type}</small>
              </div>
            ))}
          </div>
        </section>
        <section className="surface">
          <h3>Latest queries</h3>
          <div className="table-list">
            {logs.map((log) => (
              <div className="table-row" key={log.query_id}>
                <span>{log.user_query}</span>
                <small>{log.selected_tool}</small>
              </div>
            ))}
          </div>
        </section>
      </div>
    </section>
  );
}
