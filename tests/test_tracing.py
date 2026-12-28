import langfuse
import langfuse.langchain
import pytest

from app.tracing import flush_tracing, with_langfuse_tracing


@pytest.fixture(autouse=True)
def isolate_local_env(monkeypatch):
    """Prevent tests from loading real credentials from the local .env."""
    monkeypatch.setattr(
        "app.tracing.load_dotenv",
        lambda *args, **kwargs: False,
    )


def test_tracing_disabled_returns_original_config(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)

    config = {"configurable": {"thread_id": "test-thread"}}

    result = with_langfuse_tracing(config)

    assert result is config


def test_tracing_attaches_callback_when_enabled(monkeypatch):
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "test-public-key")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "test-secret-key")

    class FakeCallbackHandler:
        pass

    monkeypatch.setattr(langfuse, "get_client", lambda: object())
    monkeypatch.setattr(
        langfuse.langchain,
        "CallbackHandler",
        FakeCallbackHandler,
    )

    existing_callback = object()
    config = {
        "configurable": {"thread_id": "test-thread"},
        "callbacks": [existing_callback],
    }

    result = with_langfuse_tracing(
        config,
        run_name="test-agent-chat",
    )

    assert result is not config
    assert result["callbacks"][0] is existing_callback
    assert isinstance(result["callbacks"][1], FakeCallbackHandler)
    assert result["run_name"] == "test-agent-chat"
    assert config["callbacks"] == [existing_callback]


def test_tracing_initialization_failure_falls_back(monkeypatch):
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "test-public-key")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "test-secret-key")

    def fail_client():
        raise RuntimeError("simulated Langfuse failure")

    monkeypatch.setattr(langfuse, "get_client", fail_client)

    config = {"configurable": {"thread_id": "test-thread"}}

    result = with_langfuse_tracing(config)

    assert result is config


def test_flush_without_credentials_is_safe(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)

    flush_tracing()
