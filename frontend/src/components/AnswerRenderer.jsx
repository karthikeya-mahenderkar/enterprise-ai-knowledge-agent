function renderInline(text) {
  const parts = text.split(/(\[(?:Source:)?[^\]]+\.(?:md|txt|pdf), chunk [^\]]+\])/g);
  return parts.map((part, index) => {
    if (/\[(?:Source:)?[^\]]+\.(?:md|txt|pdf), chunk [^\]]+\]/.test(part)) {
      return (
        <span className="inline-citation" key={`${part}-${index}`}>
          {part}
        </span>
      );
    }
    return <span key={`${part}-${index}`}>{part}</span>;
  });
}

export default function AnswerRenderer({ text }) {
  if (!text) {
    return null;
  }

  const lines = text.split("\n").map((line) => line.trimEnd());
  const elements = [];
  let listItems = [];

  function flushList() {
    if (listItems.length > 0) {
      elements.push(
        <ul className="answer-list" key={`list-${elements.length}`}>
          {listItems}
        </ul>
      );
      listItems = [];
    }
  }

  lines.forEach((line, index) => {
    const trimmed = line.trim();
    if (!trimmed) {
      flushList();
      return;
    }

    if (trimmed.startsWith("## ")) {
      flushList();
      elements.push(<h3 key={`h-${index}`}>{trimmed.replace(/^##\s+/, "")}</h3>);
      return;
    }

    if (trimmed.startsWith("# ")) {
      flushList();
      elements.push(<h3 key={`h-${index}`}>{trimmed.replace(/^#\s+/, "")}</h3>);
      return;
    }

    if (trimmed.startsWith("* ") || trimmed.startsWith("- ")) {
      listItems.push(<li key={`li-${index}`}>{renderInline(trimmed.slice(2))}</li>);
      return;
    }

    flushList();
    elements.push(<p key={`p-${index}`}>{renderInline(trimmed)}</p>);
  });

  flushList();

  return <div className="answer-body">{elements}</div>;
}
