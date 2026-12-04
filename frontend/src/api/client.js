const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8002";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      message = response.statusText || message;
    }
    throw new Error(message);
  }

  return response.json();
}

export const api = {
  baseUrl: API_BASE_URL,
  health: () => request("/health"),
  ingest: (sourceDir) =>
    request("/ingest", {
      method: "POST",
      body: JSON.stringify({ source_dir: sourceDir || null }),
    }),
  documents: () => request("/documents"),
  search: (payload) =>
    request("/search", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  ask: (payload) =>
    request("/ask", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  summarize: (payload) =>
    request("/summarize", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  compare: (payload) =>
    request("/compare", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  decisionBrief: (payload) =>
    request("/decision-brief", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  logs: () => request("/logs"),
};
