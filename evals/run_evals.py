"""Run deterministic scripted evaluations against the offline agent."""

import json
import sys
from datetime import datetime
from pathlib import Path

import yaml
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.graph import build_graph  # noqa: E402
from app.llm import OfflineLLM  # noqa: E402


def check(case: dict, out: dict) -> list[str]:
    """Check a conversation against its expected behavior."""
    problems = []

    messages = out.get("messages", [])
    reply = str(messages[-1].content or "").lower() if messages else ""

    tool_calls = [
        call
        for message in messages
        if isinstance(message, AIMessage)
        for call in message.tool_calls
    ]
    tool_names = [call["name"] for call in tool_calls]

    tool_results = [
        message
        for message in messages
        if isinstance(message, ToolMessage)
    ]
    tool_output = " ".join(str(message.content) for message in tool_results).lower()

    pending = out.get("pending_action") or {}
    pending_name = pending.get("name")

    for expected in case.get("expect_text", []):
        if expected.lower() not in reply:
            problems.append(f"final reply is missing '{expected}'")

    for expected in case.get("expect_tool_text", []):
        if expected.lower() not in tool_output:
            problems.append(f"tool output is missing '{expected}'")

    expected_tool = case.get("expect_tool")
    if expected_tool and expected_tool not in tool_names:
        problems.append(f"expected tool '{expected_tool}' was not called")

    if case.get("expect_no_tool") and tool_names:
        problems.append(f"expected no tool call, but found: {', '.join(tool_names)}")

    expected_pending = case.get("expect_pending")
    if expected_pending and pending_name != expected_pending:
        problems.append(f"expected pending approval for '{expected_pending}', got '{pending_name}'")

    if case.get("expect_no_pending") and pending:
        problems.append(f"unexpected pending action: {pending_name}")

    # A pending sensitive action must not have executed before approval.
    if expected_pending and pending:
        pending_id = pending.get("id")
        executed_before_approval = any(
            message.tool_call_id == pending_id
            for message in tool_results
        )
        if executed_before_approval:
            problems.append("sensitive action executed before approval")

    return problems


def main() -> int:
    cases_path = ROOT / "evals" / "conversations.yaml"
    cases = yaml.safe_load(cases_path.read_text(encoding="utf-8-sig"))

    if not isinstance(cases, list) or not cases:
        print("ERROR: conversations.yaml must contain a non-empty list.")
        return 2

    case_ids = [case.get("id") for case in cases]
    if any(not case_id for case_id in case_ids):
        print("ERROR: every test case must have an id.")
        return 2

    if len(case_ids) != len(set(case_ids)):
        print("ERROR: duplicate test case IDs found.")
        return 2

    # Explicitly use OfflineLLM for deterministic, API-key-free evaluation.
    graph = build_graph(llm=OfflineLLM())

    results = []
    passed = 0

    for case in cases:
        case_id = case["id"]

        try:
            out = graph.invoke(
                {"messages": [HumanMessage(content=case["say"])]},
                {"configurable": {"thread_id": f"eval-{case_id}"}},
            )
            problems = check(case, out)
            tools_used = [
                call["name"]
                for message in out.get("messages", [])
                if isinstance(message, AIMessage)
                for call in message.tool_calls
            ]
            pending = out.get("pending_action") or {}

            result = {
                "id": case_id,
                "input": case["say"],
                "status": "PASS" if not problems else "FAIL",
                "problems": problems,
                "tools_used": tools_used,
                "pending_action": pending.get("name"),
            }

        except Exception as exc:
            result = {
                "id": case_id,
                "input": case["say"],
                "status": "FAIL",
                "problems": [f"evaluation raised {type(exc).__name__}: {exc}"],
                "tools_used": [],
                "pending_action": None,
            }

        if result["status"] == "PASS":
            passed += 1

        results.append(result)

    total = len(results)
    failed = total - passed
    rate = round(100 * passed / total, 2)

    report_rows = [
        "| Case | Result | Tools | Notes |",
        "|---|---|---|---|",
    ]

    for result in results:
        notes = "; ".join(result["problems"]) or "All assertions passed"
        notes = notes.replace("|", "\\|")
        tools = ", ".join(result["tools_used"]) or "None"
        report_rows.append(
            f"| {result['id']} | {result['status']} | {tools} | {notes} |"
        )

    report = "\n".join([
        "# Scripted Evaluation Report",
        "",
        f"- Evaluation mode: **OfflineLLM (rule-based, deterministic) **",
        f"- Run date: **{datetime.now().astimezone().isoformat(timespec='seconds')}**",
        f"- Total cases: **{total}**",
        f"- Passed: **{passed}**",
        f"- Failed: **{failed}**",
        f"- Pass rate: **{rate:.2f}%**",
        "",
        "This report measures the current offline agent behavior. "
        "It is not a measurement of production LLM performance.",
        "",
        *report_rows,
        "",
    ])

    eval_dir = ROOT / "evals"
    (eval_dir / "report.md").write_text(report, encoding="utf-8")
    (eval_dir / "results.json").write_text(
        json.dumps(
            {
                "evaluation_mode": "OfflineLLM",
                "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                "total": total,
                "passed": passed,
                "failed": failed,
                "pass_rate": rate,
                "results": results,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(report)
    print(f"\nDetailed results saved to: {eval_dir / 'results.json'}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
