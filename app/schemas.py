"""Structured response schemas for the SMB Vendor Bill Processing Agent."""

from typing import Literal

from pydantic import BaseModel, Field


class AgentResponse(BaseModel):
    """Standard structured response returned by the agent."""

    status: Literal[
        "success",
        "needs_approval",
        "not_found",
        "error",
    ] = Field(description="Current status of the agent response.")

    message: str = Field(
        description="A clear and concise response for the user."
    )

    tool_used: str | None = Field(
        default=None,
        description="Name of the tool used, if any.",
    )

    requires_approval: bool = Field(
        default=False,
        description="Whether human approval is required.",
    )