
from langchain_core.messages import HumanMessage, AIMessage

from app.state import AgentState
from langgraph.graph.message import add_messages


def test_messages_are_appended():
    first = [HumanMessage(content="Hello")]
    second = [AIMessage(content="Hi")]

    result = add_messages(first, second)

    assert len(result) == 2
    assert result[0].content == "Hello"
    assert result[1].content == "Hi"


def test_agent_state_supports_approval_fields():
    state: AgentState = {
        "messages": [HumanMessage(content="Send invoice reminder")],
        "pending_action": {
            "name": "send_message",
            "args": {"to": "Ravi"},
        },
        "approved": False,
    }

    assert state["approved"] is False
    assert state["pending_action"]["name"] == "send_message"


def test_agent_state_can_be_approved():
    state: AgentState = {"approved": True}

    assert state["approved"] is True
