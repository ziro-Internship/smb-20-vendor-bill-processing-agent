"""Agent graph with exact-call, human-gated execution for sensitive tools."""

from pathlib import Path

from langchain_core.messages import (
    AIMessage,
    SystemMessage,
    ToolMessage,
)
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from app.llm import get_llm
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS

SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")

def build_graph(llm=None, checkpointer=None):
    model = (llm or get_llm()).bind_tools(TOOLS)

    def agent(state: AgentState):
        reply = model.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                *state["messages"],
            ]
        )
        return {"messages": [reply]}

    def after_agent(state: AgentState):
        last = state["messages"][-1]

        if isinstance(last, AIMessage) and last.tool_calls:
            return "approval"

        return END

    def approval(state: AgentState):
        last = state["messages"][-1]

        if not isinstance(last, AIMessage):
            return {
                "pending_action": None,
                "execute_tools": False,
            }

        rejected = set(state.get("rejected_action_ids", []))
        all_calls = list(last.tool_calls)

        cancelled = [
            call for call in all_calls
            if call.get("id") in rejected
        ]

        safe_calls = [
            call for call in all_calls
            if call.get("name") not in NEEDS_APPROVAL
            and call.get("id") not in rejected
        ]

        sensitive_calls = [
            call for call in all_calls
            if call.get("name") in NEEDS_APPROVAL
            and call.get("id") not in rejected
        ]

        approved_id = state.get("approved_action_id")

        if approved_id:
            approved_call = next(
                (
                    call for call in sensitive_calls
                    if call.get("id") == approved_id
                ),
                None,
            )

            if approved_call is not None:
                narrowed_message = AIMessage(
                    id=last.id,
                    content=last.content,
                    additional_kwargs=last.additional_kwargs,
                    response_metadata=last.response_metadata,
                    tool_calls=[*safe_calls, approved_call],
                )

                return {
                    "messages": [narrowed_message],
                    "pending_action": None,
                    "approved_action_id": None,
                    "approved": False,
                    "execute_tools": True,
                }

        if sensitive_calls:
            return {
                "pending_action": sensitive_calls[0],
                "approved_action_id": None,
                "approved": False,
                "execute_tools": False,
            }

        rewritten_message = AIMessage(
            id=last.id,
            content=last.content,
            additional_kwargs=last.additional_kwargs,
            response_metadata=last.response_metadata,
            tool_calls=safe_calls,
        )

        cancelled_messages = [
            ToolMessage(
                tool_call_id=call["id"],
                content=(
                    "Action was previously rejected "
                    "and remains cancelled."
                ),
            )
            for call in cancelled
            if call.get("id")
        ]

        return {
            "messages": [
                rewritten_message,
                *cancelled_messages,
            ],
            "pending_action": None,
            "approved_action_id": None,
            "approved": False,
            "execute_tools": bool(safe_calls),
        }

    def after_approval(state: AgentState):
        if state.get("pending_action"):
            return END

        return "tools" if state.get("execute_tools") else END

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent)
    workflow.add_node("approval", approval)
    workflow.add_node("tools", ToolNode(TOOLS))

    workflow.add_edge(START, "agent")

    workflow.add_conditional_edges(
        "agent",
        after_agent,
        ["approval", END],
    )

    workflow.add_conditional_edges(
        "approval",
        after_approval,
        ["tools", END],
    )

    workflow.add_edge("tools", "agent")

    return workflow.compile(
        checkpointer=checkpointer or MemorySaver()
    )
