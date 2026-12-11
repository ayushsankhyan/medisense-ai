"""Anonymous product analytics as structured log events.

Why logs instead of writing to BigQuery directly?

* The request path never waits on (or fails because of) an analytics call.
* On Cloud Run, every JSON line written to stdout becomes a structured
  Cloud Logging entry. A log sink (created by ``deploy/gcp/deploy.sh``) copies
  entries that carry ``medisense_event`` into a BigQuery dataset, where they
  can be queried with SQL.
* Locally the same lines simply appear in the terminal.

Privacy rule: this is health-related software, so events must never contain
report text, AI output, questions, file names, emails, names or user IDs.
Only the whitelisted, non-identifying fields below are accepted; anything else
is dropped before the event is written.
"""

import json
import sys
from datetime import datetime, timezone

from app.core.config import settings

ALLOWED_FIELDS = {
    "status",          # e.g. COMPLETED / FAILED
    "file_type",       # pdf / png / jpg / jpeg
    "size_kb",         # rounded upload size
    "page_count",
    "ocr_engine",      # easyocr / gemini / pymupdf+easyocr ...
    "ocr_methods",     # e.g. "native_text,easyocr"
    "duration_ms",
    "error_type",      # exception class name only, never its message
    "source_count",    # retrieved chunks used for a chat answer
    "answered",        # False when the report lacked evidence
}

EVENT_TYPES = {
    "user_registered",
    "report_uploaded",
    "ocr_finished",
    "analysis_finished",
    "chat_answered",
}


def track(event_type: str, **fields) -> dict | None:
    """Write one analytics event as a JSON line. Never raises."""
    if not settings.ANALYTICS_ENABLED:
        return None
    try:
        if event_type not in EVENT_TYPES:
            raise ValueError(f"Unknown analytics event: {event_type}")
        payload = {
            "severity": "INFO",
            "message": f"medisense event: {event_type}",
            "medisense_event": event_type,
            "event_version": 1,
            "event_time": datetime.now(timezone.utc).isoformat(),
        }
        for key, value in fields.items():
            if key in ALLOWED_FIELDS and isinstance(value, (str, int, float, bool)):
                payload[key] = value[:100] if isinstance(value, str) else value
        sys.stdout.write(json.dumps(payload) + "\n")
        sys.stdout.flush()
        return payload
    except Exception:
        # Analytics must never break a user request.
        return None
