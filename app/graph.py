"""Agent graph with exact-call, human-gated execution for sensitive tools."""
from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from app.llm import get_llm
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS

SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / "system.md").read_text(encoding="utf-8")


def build_graph(llm=None, checkpointer=None):
    model = (llm or get_llm()).bind_tools(TOOLS)

    def agent(state: AgentState):
        reply = model.invoke([SystemMessage(content=SYSTEM_PROMPT), *state["messages"]])
        return {"messages": [reply]}

    def after_agent(state: AgentState):
        last = state["messages"][-1]
        return "approval" if isinstance(last, AIMessage) and last.tool_calls else END

    def approval(state: AgentState):
        last = state["messages"][-1]
        rejected = set(state.get("rejected_action_ids", []))
        all_calls = list(last.tool_calls)
        cancelled = [c for c in all_calls if c.get("id") in rejected]
        safe_calls = [c for c in all_calls if c.get("name") not in NEEDS_APPROVAL
                      and c.get("id") not in rejected]
        calls = [c for c in all_calls if c.get("name") in NEEDS_APPROVAL
                 and c.get("id") not in rejected]
        approved_id = state.get("approved_action_id")

        if approved_id:
            exact = next((c for c in calls if c.get("id") == approved_id), None)
            if exact is not None:
                # Only the specifically approved call is visible to ToolNode.
                narrowed = AIMessage(
                    id=last.id, content=last.content, additional_kwargs=last.additional_kwargs,
                    response_metadata=last.response_metadata, tool_calls=[*safe_calls, exact],
                )
                return {"messages": [narrowed], "pending_action": None,
                        "approved_action_id": None, "approved": False, "execute_tools": True}

        if calls:
            # Do not replace an already pending call with later model output.
            return {"pending_action": calls[0], "approved_action_id": None,
                    "approved": False, "execute_tools": False}
        rewritten = AIMessage(
            id=last.id, content=last.content, additional_kwargs=last.additional_kwargs,
            response_metadata=last.response_metadata, tool_calls=safe_calls,
        )
        cancelled_messages = [
            ToolMessage(tool_call_id=call["id"], content="Action was previously rejected and remains cancelled.")
            for call in cancelled if call.get("id")
        ]
        return {"messages": [rewritten, *cancelled_messages], "pending_action": None,
                "approved_action_id": None, "approved": False,
                "execute_tools": bool(safe_calls)}

    def after_approval(state: AgentState):
        if state.get("pending_action"):
            return END
        return "tools" if state.get("execute_tools") else END

    g = StateGraph(AgentState)
    g.add_node("agent", agent)
    g.add_node("approval", approval)
    g.add_node("tools", ToolNode(TOOLS))
    g.add_edge(START, "agent")
    g.add_conditional_edges("agent", after_agent, ["approval", END])
    g.add_conditional_edges("approval", after_approval, ["tools", END])
    g.add_edge("tools", "agent")
    return g.compile(checkpointer=checkpointer or MemorySaver())


if __name__ == "__main__":
    from dotenv import load_dotenv
    from langchain_core.messages import HumanMessage, ToolMessage

    load_dotenv()
    graph = build_graph()
    config = {"configurable": {"thread_id": "cli"}}
    print("Type a message (Ctrl+C to stop).")
    while True:
        out = graph.invoke({"messages": [HumanMessage(content=input("> "))]}, config)
        action = out.get("pending_action")
        if action:
            print(f"Needs your approval: {action}")
            approve = input("Approve? (y/n) ").strip().lower() == "y"
            if approve:
                graph.update_state(config, {"approved_action_id": action["id"]}, as_node="agent")
                out = graph.invoke(None, config)
            else:
                graph.update_state(config, {
                    "pending_action": None,
                    "rejected_action_ids": [*out.get("rejected_action_ids", []), action["id"]],
                    "messages": [ToolMessage(
                        tool_call_id=action["id"], content="Action rejected and cancelled.",
                    )],
                })
                print("Okay, cancelled.")
                continue
        print(out["messages"][-1].content)
