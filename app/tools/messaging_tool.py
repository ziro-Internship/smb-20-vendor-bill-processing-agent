"""Safe messaging tools for vendor bill processing."""

import json

from langchain_core.tools import tool


@tool
def prepare_vendor_message(
    vendor_name: str,
    message: str,
    channel: str = "email",
) -> str:
    """Prepare a vendor notification without sending it."""

    vendor_name = vendor_name.strip()
    message = message.strip()
    channel = channel.strip().lower()

    allowed_channels = {"email", "whatsapp", "sms"}

    if not vendor_name or not message:
        return json.dumps({
            "status": "error",
            "message": "Vendor name and message are required.",
        })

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