
import pytest
from fastapi.testclient import TestClient

from app.api import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_chat_and_approve():
    response = client.post(
        "/chat",
        json={
            "thread_id": "api1",
            "message": "send Asha: meeting at 5",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["pending_action"]["name"] == "send_message"

    response = client.post(
        "/approve",
        json={
            "thread_id": "api1",
            "approve": True,
            "action_id": data["pending_action"]["id"],
        },
    )

    assert response.status_code == 200
    assert "(demo) message to Asha" in response.json()["reply"]
    assert response.json()["pending_action"] is None


def test_rejection_is_durable_across_chat_and_old_approval():
    thread = "api-rejected"

    first = client.post(
        "/chat",
        json={
            "thread_id": thread,
            "message": "send Ravi: confidential update",
        },
    )

    assert first.status_code == 200
    action_id = first.json()["pending_action"]["id"]

    rejected = client.post(
        "/approve",
        json={
            "thread_id": thread,
            "approve": False,
            "action_id": action_id,
        },
    )

    assert rejected.status_code == 200
    assert rejected.json()["pending_action"] is None

    later = client.post(
        "/chat",
        json={"thread_id": thread, "message": "hello"},
    )

    assert later.status_code == 200
    assert "(demo) message to Ravi" not in later.json()["reply"]

    replay = client.post(
        "/approve",
        json={
            "thread_id": thread,
            "approve": True,
            "action_id": action_id,
        },
    )

    assert replay.status_code == 409


def test_approval_without_pending_action_is_rejected():
    response = client.post(
        "/approve",
        json={
            "thread_id": "api-empty-approval",
            "approve": True,
            "action_id": "fake",
        },
    )

    assert response.status_code == 409


def test_approval_must_match_exact_pending_action():
    first = client.post(
        "/chat",
        json={
            "thread_id": "api-mismatch",
            "message": "send Asha: exact approval",
        },
    )

    assert first.status_code == 200

    response = client.post(
        "/approve",
        json={
            "thread_id": "api-mismatch",
            "approve": True,
            "action_id": "other-call",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Approval does not match the pending action."
    )
    assert first.json()["pending_action"]["id"] != "other-call"


@pytest.mark.parametrize(
    "payload",
    [
        {"thread_id": "", "message": "hello"},
        {"thread_id": "api-invalid", "message": ""},
        {"thread_id": "x" * 101, "message": "hello"},
        {"thread_id": "api-invalid", "message": "x" * 4001},
    ],
)
def test_chat_rejects_invalid_input_lengths(payload):
    response = client.post("/chat", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"thread_id": "", "approve": True, "action_id": "call-1"},
        {"thread_id": "api-invalid", "approve": True, "action_id": ""},
        {"thread_id": "x" * 101, "approve": True, "action_id": "call-1"},
        {"thread_id": "api-invalid", "approve": True, "action_id": "x" * 201},
    ],
)
def test_approve_rejects_invalid_input_lengths(payload):
    response = client.post("/approve", json=payload)

    assert response.status_code == 422


def test_chat_handles_unexpected_graph_failure(monkeypatch):
    def failing_invoke(*args, **kwargs):
        raise RuntimeError("simulated model failure")

    monkeypatch.setattr("app.api.graph.invoke", failing_invoke)

    response = client.post(
        "/chat",
        json={
            "thread_id": "api-chat-failure",
            "message": "hello",
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Agent execution failed."


def test_approval_handles_unexpected_graph_failure(monkeypatch):
    first = client.post(
        "/chat",
        json={
            "thread_id": "api-approval-failure",
            "message": "send Asha: meeting update",
        },
    )

    assert first.status_code == 200
    action_id = first.json()["pending_action"]["id"]

    def failing_invoke(*args, **kwargs):
        raise RuntimeError("simulated tool failure")

    monkeypatch.setattr("app.api.graph.invoke", failing_invoke)

    response = client.post(
        "/approve",
        json={
            "thread_id": "api-approval-failure",
            "approve": True,
            "action_id": action_id,
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Agent execution failed."
