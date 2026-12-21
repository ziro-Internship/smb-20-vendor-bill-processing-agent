
from langchain_core.messages import HumanMessage

from app.llm import get_structured_llm
from app.schemas import AgentResponse


def test_structured_llm_returns_agent_response():
    llm = get_structured_llm()

    result = llm.invoke([
        HumanMessage(content="hello")
    ])

    assert isinstance(result, AgentResponse)
    assert result.status == "success"
    assert result.message


def test_structured_llm_identifies_lookup_tool():
    llm = get_structured_llm()

    result = llm.invoke([
        HumanMessage(content="find Hyderabad")
    ])

    assert isinstance(result, AgentResponse)
    assert result.tool_used == "lookup_record"
    assert result.requires_approval is False


def test_structured_llm_identifies_approval_required_action():
    llm = get_structured_llm()

    result = llm.invoke([
        HumanMessage(content="send Ravi: your order is ready")
    ])

    assert isinstance(result, AgentResponse)
    assert result.status == "needs_approval"
    assert result.tool_used == "send_message"
    assert result.requires_approval is True
