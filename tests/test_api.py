from fastapi.testclient import TestClient

from app.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"ok": True}


def test_chat_and_approve():
    r = client.post("/chat", json={"thread_id": "api1", "message": "send Asha: meeting at 5"}).json()
    assert r["pending_action"]["name"] == "send_message"
    r = client.post("/approve", json={"thread_id": "api1", "approve": True,
                                       "action_id": r["pending_action"]["id"]}).json()
    assert "(demo) message to Asha" in r["reply"]


def test_rejection_is_durable_across_chat_and_old_approval():
    thread = "api-rejected"
    first = client.post("/chat", json={"thread_id": thread,
                                       "message": "send Ravi: confidential update"}).json()
    action_id = first["pending_action"]["id"]
    rejected = client.post("/approve", json={"thread_id": thread,
                                               "approve": False,
                                               "action_id": action_id})
    assert rejected.status_code == 200
    later = client.post("/chat", json={"thread_id": thread, "message": "hello"}).json()
    assert "(demo) message to Ravi" not in later["reply"]
    replay = client.post("/approve", json={"thread_id": thread,
                                            "approve": True,
                                            "action_id": action_id})
    assert replay.status_code == 409


def test_approval_without_pending_action_is_rejected():
    response = client.post("/approve", json={"thread_id": "api-empty-approval",
                                               "approve": True, "action_id": "fake"})
    assert response.status_code == 409


def test_approval_must_match_exact_pending_action():
    first = client.post("/chat", json={"thread_id": "api-mismatch",
                                       "message": "send Asha: exact approval"}).json()
    response = client.post("/approve", json={"thread_id": "api-mismatch",
                                               "approve": True, "action_id": "other-call"})
    assert response.status_code == 409
    assert response.json()["detail"] == "Approval does not match the pending action."
    assert first["pending_action"]["id"] != "other-call"
