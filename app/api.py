
"""HTTP API for the SMB Vendor Bill Processing Agent."""

import logging
from collections import defaultdict
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from langchain_core.messages import HumanMessage, ToolMessage
from pydantic import BaseModel, Field

from app.graph import build_graph
from app.tracing import with_langfuse_tracing

load_dotenv()

logger = logging.getLogger(__name__)

app = FastAPI(title="Agent API")
graph = build_graph()
_thread_locks: defaultdict[str, Lock] = defaultdict(Lock)


class ChatIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)


class ApproveIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool
    action_id: str = Field(min_length=1, max_length=200)


def _config(thread_id: str):
    return {"configurable": {"thread_id": thread_id}}


@app.get("/")
def home():
    index_file = Path(__file__).resolve().parent.parent / "web" / "index.html"

    if not index_file.is_file():
        raise HTTPException(
            status_code=404,
            detail="Web chat page not found.",
        )

    return FileResponse(index_file, media_type="text/html")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat")
def chat(body: ChatIn):
    config = _config(body.thread_id)

    with _thread_locks[body.thread_id]:
        try:
            existing = graph.get_state(config).values
            pending = existing.get("pending_action")

            if pending:
                return {
                    "reply": (
                        "A sensitive action is awaiting a decision. "
                        "Approve or reject that pending action first."
                    ),
                    "pending_action": pending,
                }

            out = graph.invoke(
                {"messages": [HumanMessage(content=body.message)]},
                with_langfuse_tracing(config, run_name="agent-chat"),
            )

            return {
                "reply": out["messages"][-1].content,
                "pending_action": out.get("pending_action"),
            }

        except Exception:
            logger.exception(
                "Agent chat execution failed for thread %s",
                body.thread_id,
            )
            raise HTTPException(
                status_code=500,
                detail="Agent execution failed.",
            ) from None


@app.post("/approve")
def approve(body: ApproveIn):
    config = _config(body.thread_id)

    with _thread_locks[body.thread_id]:
        try:
            values = graph.get_state(config).values
            pending = values.get("pending_action")

            if not pending or not pending.get("id"):
                raise HTTPException(
                    status_code=409,
                    detail="No valid pending action to decide.",
                )

            if body.action_id != pending["id"]:
                raise HTTPException(
                    status_code=409,
                    detail="Approval does not match the pending action.",
                )

            if not body.approve:
                graph.update_state(
                    config,
                    {
                        "pending_action": None,
                        "approved_action_id": None,
                        "approved": False,
                        "execute_tools": False,
                        "rejected_action_ids": list(dict.fromkeys([
                            *values.get("rejected_action_ids", []),
                            pending["id"],
                        ])),
                        "messages": [
                            ToolMessage(
                                tool_call_id=pending["id"],
                                content=(
                                    "Action rejected and permanently "
                                    "cancelled for this tool call."
                                ),
                            )
                        ],
                    },
                )

                return {
                    "reply": "Okay, I won't do that.",
                    "pending_action": None,
                }

            graph.update_state(
                config,
                {
                    "approved_action_id": pending["id"],
                    "approved": False,
                },
                as_node="agent",
            )

            out = graph.invoke(None, with_langfuse_tracing(config, run_name="agent-approval"))

            return {
                "reply": out["messages"][-1].content,
                "pending_action": out.get("pending_action"),
            }

        except HTTPException:
            raise

        except Exception:
            logger.exception(
                "Agent approval execution failed for thread %s",
                body.thread_id,
            )
            raise HTTPException(
                status_code=500,
                detail="Agent execution failed.",
            ) from None
