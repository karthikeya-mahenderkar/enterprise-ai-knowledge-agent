import { Bot, Clock3, Database, Send, Sparkles, User } from "lucide-react";
import { useState } from "react";

import { api } from "../api/client.js";
import AnswerRenderer from "../components/AnswerRenderer.jsx";
import LoadingState from "../components/LoadingState.jsx";
import RetrievedChunkCard from "../components/RetrievedChunkCard.jsx";

const toolLabels = {
  retrieve_documents: "Grounded answer",
  summarize_document: "Document summary",
  compare_documents: "Document comparison",
  extract_action_items: "Action item extraction",
  generate_decision_brief: "Decision brief",
  cite_sources: "Source lookup",
};

const promptSuggestions = [
  "Should we approve production access for Northstar Analytics?",
  "What must vendors complete before receiving production data?",
  "Summarize the launch readiness blockers.",
  "Extract action items from the support escalation process.",
];

export default function AgentChat() {
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function ask() {
    const trimmedQuery = query.trim();
    if (!trimmedQuery || loading) {
      return;
    }

    setLoading(true);
    setError("");
    setMessages((current) => [...current, { role: "user", content: trimmedQuery }]);
    setQuery("");

    try {
      const result = await api.ask({ query: trimmedQuery, k: 5 });
      setResponse(result);
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: result.answer,
          meta: {
            selectedTool: result.selected_tool,
            latencyMs: result.latency_ms,
            citations: result.citations,
          },
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      ask();
    }
  }

  return (
    <section className="agent-workspace">
      <div className="chat-main">
        <header className="agent-header">
          <div>
            <p className="eyebrow">LangGraph RAG</p>
            <h2>Enterprise AI Knowledge Agent</h2>
          </div>
          <div className="status-pill">
            <Sparkles size={16} />
            Gemini
          </div>
        </header>

        <div className="chat-thread">
          {messages.length === 0 ? (
            <div className="empty-chat">
              <div className="empty-icon">
                <Bot size={24} />
              </div>
              <h3>Ask a business question</h3>
              <div className="suggestion-grid">
                {promptSuggestions.map((suggestion) => (
                  <button
                    className="suggestion-chip"
                    key={suggestion}
                    onClick={() => setQuery(suggestion)}
                    type="button"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((message, index) => (
              <article className={`chat-message ${message.role}`} key={`${message.role}-${index}`}>
                <div className="message-avatar">
                  {message.role === "assistant" ? <Bot size={17} /> : <User size={17} />}
                </div>
                <div className="message-content">
                  {message.meta ? (
                    <div className="answer-meta">
                      <span>{toolLabels[message.meta.selectedTool] || message.meta.selectedTool}</span>
                      <span>
                        <Clock3 size={14} />
                        {message.meta.latencyMs} ms
                      </span>
                    </div>
                  ) : null}
                  {message.role === "assistant" ? (
                    <>
                      <AnswerRenderer text={message.content} />
                      {message.meta?.citations?.length > 0 ? (
                        <div className="source-strip">
                          {message.meta.citations.map((citation) => (
                            <span className="source-chip" key={citation}>
                              {citation}
                            </span>
                          ))}
                        </div>
                      ) : null}
                    </>
                  ) : (
                    <p>{message.content}</p>
                  )}
                </div>
              </article>
            ))
          )}
          {loading ? (
            <article className="chat-message assistant">
              <div className="message-avatar">
                <Bot size={17} />
              </div>
              <div className="message-content thinking">
                <LoadingState label="Thinking" />
              </div>
            </article>
          ) : null}
          {error ? <div className="alert">{error}</div> : null}
        </div>

        <div className="composer">
          <textarea
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask about policies, memos, risks, action items, or decisions..."
          />
          <button className="send-button" onClick={ask} disabled={loading || !query.trim()} type="button">
            <Send size={19} />
          </button>
        </div>
      </div>

      <aside className="context-rail">
        <div className="rail-card">
          <div className="section-heading">
            <h3>Evidence</h3>
            <span>{response?.retrieved_chunks?.length || 0} chunks</span>
          </div>
          {response?.retrieved_chunks?.length ? (
            <div className="result-list compact-results">
              {response.retrieved_chunks.map((chunk) => (
                <RetrievedChunkCard chunk={chunk} key={chunk.chunk_id} />
              ))}
            </div>
          ) : (
            <div className="rail-empty">
              <Database size={20} />
              <span>No evidence selected</span>
            </div>
          )}
        </div>
      </aside>
    </section>
  );
}
