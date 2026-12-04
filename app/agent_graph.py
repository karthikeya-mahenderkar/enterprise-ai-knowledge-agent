from typing import TypedDict

from langgraph.graph import END, StateGraph

from app.citation import unique_citations
from app.rag_tools import RAGToolService
from app.schemas import RetrievedChunk


class AgentState(TypedDict, total=False):
    query: str
    k: int
    selected_tool: str
    answer: str
    retrieved_chunks: list[RetrievedChunk]
    citations: list[str]


def select_tool(query: str) -> str:
    lowered = query.lower()
    if any(word in lowered for word in ["compare", "difference", "differences", "versus", "vs"]):
        return "compare_documents"
    if any(word in lowered for word in ["summarize", "summary", "overview"]):
        return "summarize_document"
    if any(word in lowered for word in ["action", "next step", "todo", "risk", "requirement"]):
        return "extract_action_items"
    if any(word in lowered for word in ["decision brief", "brief", "recommendation"]):
        return "generate_decision_brief"
    if any(word in lowered for word in ["source", "citation", "cite"]):
        return "cite_sources"
    return "retrieve_documents"


class LangGraphRAGAgent:
    def __init__(self, tools: RAGToolService) -> None:
        self.tools = tools
        self.graph = self._build_graph()

    def invoke(self, query: str, k: int = 5) -> AgentState:
        return self.graph.invoke({"query": query, "k": k})

    def _build_graph(self):
        workflow = StateGraph(AgentState)
        workflow.add_node("route", self._route)
        workflow.add_node("run_tool", self._run_tool)
        workflow.set_entry_point("route")
        workflow.add_edge("route", "run_tool")
        workflow.add_edge("run_tool", END)
        return workflow.compile()

    def _route(self, state: AgentState) -> AgentState:
        return {"selected_tool": select_tool(state["query"])}

    def _run_tool(self, state: AgentState) -> AgentState:
        query = state["query"]
        k = state.get("k", 5)
        selected_tool = state["selected_tool"]

        if selected_tool == "summarize_document":
            answer, chunks = self.tools.answer_question(query, k=k)
        elif selected_tool == "compare_documents":
            answer, chunks = self.tools.answer_question(query, k=k)
        elif selected_tool == "extract_action_items":
            answer, chunks = self.tools.extract_action_items(query, k=max(k, 8))
        elif selected_tool == "generate_decision_brief":
            answer, chunks = self.tools.generate_decision_brief(query, k=max(k, 8))
        elif selected_tool == "cite_sources":
            _, chunks = self.tools.retrieve_documents(query, k=k)
            answer = "\n".join(unique_citations(chunks)) if chunks else "No citations found."
        else:
            answer, chunks = self.tools.answer_question(query, k=k)

        return {
            "answer": answer,
            "retrieved_chunks": chunks,
            "citations": unique_citations(chunks),
        }
