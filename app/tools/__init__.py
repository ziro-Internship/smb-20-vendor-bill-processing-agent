"""Your agent's tools (Days 6-7)."""

from app.tools.example_tool import lookup_record, send_message
from app.tools.database_tool import database_lookup, search_records

TOOLS = [
    lookup_record,
    send_message,
    database_lookup,
    search_records,
]

# Tools that change something in the real world need human approval.
NEEDS_APPROVAL = {"send_message"}