"""The agent's checkpointed conversation and approval state."""
from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    messages: Annotated[list[BaseMessage], add_messages]
    pending_action: dict[str, Any] | None
    # Exact tool-call ID approved by a human. Legacy ``approved`` is ignored.
    approved_action_id: str | None
    # IDs are retained for the lifetime of the thread so cancelled calls cannot replay.
    rejected_action_ids: list[str]
    execute_tools: bool
    approved: bool
