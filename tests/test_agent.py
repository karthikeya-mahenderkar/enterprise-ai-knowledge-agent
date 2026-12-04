from app.agent_graph import select_tool


def test_select_tool_routes_common_intents() -> None:
    assert select_tool("Compare the security policies") == "compare_documents"
    assert select_tool("Summarize the vendor policy") == "summarize_document"
    assert select_tool("Extract action items and risks") == "extract_action_items"
    assert select_tool("Create a decision brief") == "generate_decision_brief"
    assert select_tool("Show source citations") == "cite_sources"
    assert select_tool("What does the policy require?") == "retrieve_documents"
