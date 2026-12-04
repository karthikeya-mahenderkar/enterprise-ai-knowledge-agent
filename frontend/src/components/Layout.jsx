import {
  BarChart3,
  BookOpen,
  Bot,
  ClipboardCheck,
  FileSearch,
  Files,
  GitCompare,
  Inbox,
} from "lucide-react";

const primaryNavItem = { id: "chat", label: "RAG Agent", icon: Bot };

const utilityNavItems = [
  { id: "ingestion", label: "Ingestion", icon: Inbox },
  { id: "search", label: "Search", icon: FileSearch },
  { id: "summary", label: "Summary", icon: BookOpen },
  { id: "compare", label: "Compare", icon: GitCompare },
  { id: "brief", label: "Decision Brief", icon: ClipboardCheck },
  { id: "evaluation", label: "Evaluation", icon: Files },
  { id: "overview", label: "System", icon: BarChart3 },
];

export default function Layout({ activePage, onPageChange, children }) {
  const PrimaryIcon = primaryNavItem.icon;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">EK</div>
          <div>
            <h1>Enterprise AI Knowledge</h1>
            <p>RAG Agent</p>
          </div>
        </div>
        <nav className="nav-list">
          <button
            className={activePage === primaryNavItem.id ? "nav-item active primary-nav" : "nav-item primary-nav"}
            onClick={() => onPageChange(primaryNavItem.id)}
            type="button"
            title={primaryNavItem.label}
          >
            <PrimaryIcon size={19} />
            <span>{primaryNavItem.label}</span>
          </button>
          <div className="nav-section-label">Tools</div>
          {utilityNavItems.map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.id}
                className={activePage === item.id ? "nav-item active" : "nav-item"}
                onClick={() => onPageChange(item.id)}
                type="button"
                title={item.label}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}
