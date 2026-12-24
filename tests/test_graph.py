from langchain_core.messages import HumanMessage, ToolMessage

from app.graph import build_graph
from app.llm import OfflineLLM


def run(graph, thread, text):
    return graph.invoke({"messages": [HumanMessage(content=text)]}, {"configurable": {"thread_id": thread}})


def test_lookup_runs_end_to_end():
    out = run(build_graph(OfflineLLM()), "t1", "find Hyderabad")
    assert "Here is what I found" in out["messages"][-1].content
    assert not out.get("pending_action")


def test_risky_tool_waits_for_approval():
    graph = build_graph(OfflineLLM())
    out = run(graph, "t2", "send Ravi: your order is ready")
    assert out["pending_action"]["name"] == "send_message"

    config = {"configurable": {"thread_id": "t2"}}
    graph.update_state(config, {"approved_action_id": out["pending_action"]["id"]}, as_node="agent")
    out = graph.invoke(None, config)
    assert not out.get("pending_action")
    assert "(demo) message to Ravi" in out["messages"][-1].content


def test_plain_question_gets_an_answer():
    out = run(build_graph(OfflineLLM()), "t3", "hello")
    assert out["messages"][-1].content


def test_conversation_history_is_retained_for_same_thread():
    graph = build_graph(OfflineLLM())
    run(graph, "memory-thread", "first turn")
    out = run(graph, "memory-thread", "second turn")

    assert [message.content for message in out["messages"][:3:2]] == [
        "first turn",
        "second turn",
    ]
    assert len(out["messages"]) == 4


def test_conversation_history_is_isolated_by_thread_id():
    graph = build_graph(OfflineLLM())
    first = run(graph, "thread-one", "message for thread one")
    second = run(graph, "thread-two", "message for thread two")

    assert len(first["messages"]) == len(second["messages"]) == 2
    assert "message for thread one" in [
        message.content for message in first["messages"]
    ]
    assert "message for thread one" not in [
        message.content for message in second["messages"]
    ]


def test_agent_searches_csv_records_for_invoice_question():
    out = run(
        build_graph(OfflineLLM()),
        "invoice-search",
        "What is the status and amount of invoice 1001?",
    )
    tool_results = [
        message for message in out["messages"]
        if isinstance(message, ToolMessage)
    ]

    assert tool_results
    assert '"invoice_id": "1001"' in tool_results[0].content
    assert "Paid" in tool_results[0].content
