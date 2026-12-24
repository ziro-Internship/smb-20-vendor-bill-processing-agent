"""Safe messaging tools for vendor bill processing."""

import json
from typing import Any

from langchain_core.tools import tool


@tool
def prepare_vendor_message(
    vendor_name: Any,
    message: Any,
    channel: Any = "email",
) -> str:
    """Prepare a vendor notification without sending it."""

    if not isinstance(vendor_name, str) or not isinstance(message, str) or not isinstance(channel, str):
        return json.dumps({"status": "error", "code": "invalid_input", "message": "Vendor name, message, and channel must be text."})
    vendor_name = vendor_name.strip()
    message = message.strip()
    channel = channel.strip().lower()

    allowed_channels = {"email", "whatsapp", "sms"}

    if not vendor_name or not message:
        return json.dumps({
            "status": "error",
            "message": "Vendor name and message are required.",
        })

    if len(vendor_name) > 200 or len(message) > 2000 or any(ord(c) < 32 and c not in "\n\t" for c in vendor_name + message):
        return json.dumps({"status": "error", "code": "invalid_input", "message": "Vendor name or message is malformed or too long."})

    if channel not in allowed_channels:
        return json.dumps({
            "status": "error",
            "message": "Unsupported messaging channel.",
        })

    return json.dumps({
        "status": "prepared",
        "vendor_name": vendor_name,
        "channel": channel,
        "message": message,
        "sent": False,
    }, ensure_ascii=False)
