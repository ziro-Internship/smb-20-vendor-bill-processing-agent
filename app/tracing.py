"""Optional Langfuse tracing integration for LangGraph."""

import logging
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"


def tracing_enabled() -> bool:
    """Enable tracing only when both credentials are configured."""
    load_dotenv(ENV_FILE, override=False)

    return bool(
        os.getenv("LANGFUSE_PUBLIC_KEY", "").strip()
        and os.getenv("LANGFUSE_SECRET_KEY", "").strip()
    )


def with_langfuse_tracing(
    config: dict[str, Any],
    run_name: str | None = None,
) -> dict[str, Any]:
    """Attach Langfuse callbacks without making tracing mandatory."""
    if not tracing_enabled():
        return config

    try:
        from langfuse import get_client
        from langfuse.langchain import CallbackHandler

        get_client()

        traced_config = dict(config)
        existing_callbacks = traced_config.get("callbacks")

        if existing_callbacks is None:
            callbacks = []
        elif isinstance(existing_callbacks, (list, tuple)):
            callbacks = list(existing_callbacks)
        else:
            logger.warning("Unsupported callback manager; tracing skipped.")
            return config

        callbacks.append(CallbackHandler())
        traced_config["callbacks"] = callbacks

        if run_name:
            traced_config["run_name"] = run_name

        return traced_config

    except Exception:
        logger.exception("Langfuse initialization failed; continuing without tracing.")
        return config


def flush_tracing() -> None:
    """Flush buffered Langfuse traces."""
    if not tracing_enabled():
        return

    try:
        from langfuse import get_client
        get_client().flush()
    except Exception:
        logger.exception("Unable to flush Langfuse traces.")
