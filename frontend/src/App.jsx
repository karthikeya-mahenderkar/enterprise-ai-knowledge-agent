import { useState } from "react";

import Layout from "./components/Layout.jsx";
import AgentChat from "./pages/AgentChat.jsx";
import DecisionBrief from "./pages/DecisionBrief.jsx";
import DocumentComparison from "./pages/DocumentComparison.jsx";
import DocumentIngestion from "./pages/DocumentIngestion.jsx";
import DocumentSummary from "./pages/DocumentSummary.jsx";
import Evaluation from "./pages/Evaluation.jsx";
import Overview from "./pages/Overview.jsx";
import SemanticSearch from "./pages/SemanticSearch.jsx";

const pages = {
  overview: <Overview />,
  ingestion: <DocumentIngestion />,
  search: <SemanticSearch />,
  chat: <AgentChat />,
  summary: <DocumentSummary />,
  compare: <DocumentComparison />,
  brief: <DecisionBrief />,
  evaluation: <Evaluation />,
};

export default function App() {
  const [activePage, setActivePage] = useState("chat");

  return (
    <Layout activePage={activePage} onPageChange={setActivePage}>
      {pages[activePage]}
    </Layout>
  );
}
