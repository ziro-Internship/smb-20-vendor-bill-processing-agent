
"""Language model configuration and structured-output support."""

import os
import re
import uuid

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    ToolMessage,
)

from app.schemas import AgentResponse

DATA_QUERY_PATTERN = re.compile(
    r"\b(?:invoice|invoices|bill|bills|vendor|vendors|supplier|suppliers|"
    r"payment|payments|paid|transaction|transactions|line item|line items|"
    r"processing log|processing logs)\b",
    re.I,
)


class OfflineStructuredLLM:
    """Structured-output adapter for offline testing."""

    def __init__(self, llm, schema):
        self.llm = llm
        self.schema = schema

    def invoke(self, messages: list[BaseMessage]):
        response = self.llm.invoke(messages)
        tool_calls = getattr(response, "tool_calls", [])

        if tool_calls:
            tool_name = tool_calls[0]["name"]

            from app.tools import NEEDS_APPROVAL

            requires_approval = tool_name in NEEDS_APPROVAL

            return self.schema(
                status="needs_approval" if requires_approval else "success",
                message=f"Tool call requested: {tool_name}",
                tool_used=tool_name,
                requires_approval=requires_approval,
            )

        return self.schema(
            status="success",
            message=str(response.content),
            tool_used=None,
            requires_approval=False,
        )


class OfflineLLM:
    """Rule-based stand-in for testing without an API key."""

    def bind_tools(self, tools):
        self.tools = {tool.name: tool for tool in tools}
        return self

    def with_structured_output(self, schema):
        return OfflineStructuredLLM(self, schema)

    def invoke(self, messages: list[BaseMessage]) -> AIMessage:
        last = messages[-1]

        if isinstance(last, ToolMessage):
            return AIMessage(
                content=f"Here is what I found: {last.content}"
            )

        text = last.content if isinstance(last, HumanMessage) else ""
        text = text if isinstance(text, str) else str(text)

        # Detect requests to prepare or draft a vendor message.
        prepare_request = re.search(
            r"\b(?:prepare|draft|compose)\b.*\bmessage\b"
            r"|\buse\s+send_message\b",
            text,
            re.I,
        )

        if prepare_request:
            recipient_match = re.search(
                r"\bmessage\s+to\s+(.+?)(?:\s+(?:asking|saying|with\s+the\s+text|"
                r"about)\b|[.!?]|$)",
                text,
                re.I,
            )

            recipient = (
                recipient_match.group(1).strip()
                if recipient_match
                else ""
            )

            invoice_match = re.search(
                r"\bINV-[A-Z0-9-]+\b",
                text,
                re.I,
            )

            invoice_reference = (
                f"invoice {invoice_match.group(0)}"
                if invoice_match
                else "your pending invoice"
            )

            message = (
                f"Hello {recipient}, could you please share an update "
                f"on the status of {invoice_reference}? Thank you."
            )

            return _call(
                "send_message",
                {
                    "to": recipient,
                    "text": message,
                },
            )

        # Existing simple send command.
        sent = re.search(
            r"(?:send|message)\s+(\w+)\s*[:,-]\s*(.+)",
            text,
            re.I,
        )

        if sent:
            return _call(
                "send_message",
                {
                    "to": sent.group(1),
                    "text": sent.group(2).strip(),
                },
            )

        # Read-only dataset search.
        if DATA_QUERY_PATTERN.search(text):
            return _call(
                "search_records",
                {"query": text.strip()},
            )

        found = re.search(
            r"(?:find|look ?up|search)\s+(.+)",
            text,
            re.I,
        )

        if found:
            return _call(
                "lookup_record",
                {"query": found.group(1).strip(" .?!")},
            )

        return AIMessage(
            content=(
                "I can look up records ('find <name or city>'), "
                "prepare a vendor message, or send a message "
                "('send <name>: <text>')."
            )
        )


def _call(name: str, args: dict) -> AIMessage:
    return AIMessage(
        content="",
        tool_calls=[
            {
                "name": name,
                "args": args,
                "id": f"call_{uuid.uuid4().hex[:8]}",
            }
        ],
    )


def get_llm():
    """Return the configured real or offline language model."""

    model = os.getenv("LLM_MODEL", "").strip()

    if not model:
        return OfflineLLM()

    from langchain.chat_models import init_chat_model

    return init_chat_model(model, temperature=0)


def get_structured_llm():
    """Return an LLM configured for AgentResponse structured output."""

    return get_llm().with_structured_output(AgentResponse)
