import { RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";

import { api } from "../api/client.js";

export default function Evaluation() {
  const [logs, setLogs] = useState([]);
  const [error, setError] = useState("");

  async function refresh() {
    setError("");
    try {
      setLogs(await api.logs());
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  return (
    <section className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">Evaluation</p>
          <h2>Manual Evaluation</h2>
        </div>
        <button className="icon-button text-button" onClick={refresh} type="button">
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>
      {error ? <div className="alert">{error}</div> : null}
      <section className="surface">
        <h3>Checklist</h3>
        <div className="check-grid">
          <span>Correct source appears in top 5 chunks</span>
          <span>Answer includes citation</span>
          <span>No unsupported claim</span>
          <span>Latency acceptable for demo</span>
        </div>
      </section>
      <section className="surface">
        <h3>Recent query logs</h3>
        <div className="table-list">
          {logs.map((log) => (
            <div className="table-row tall" key={log.query_id}>
              <span>{log.user_query}</span>
              <small>
                {log.selected_tool} · {log.latency_ms} ms
              </small>
            </div>
          ))}
        </div>
      </section>
    </section>
  );
}
