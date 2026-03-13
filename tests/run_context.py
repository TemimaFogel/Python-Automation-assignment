"""Read run context (artifact root, run ID) written by global setup."""

import json
from pathlib import Path
from typing import Any, Dict, Optional


def _run_context_file_path() -> Path:
    """Path at runtime so it matches global_setup regardless of import-time cwd."""
    return Path.cwd() / "reports" / ".run-context.json"


def get_run_context() -> Optional[Dict[str, Any]]:
    try:
        path = _run_context_file_path()
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
        if not data.get("artifactRootPath"):
            return None
        return data
    except Exception:
        return None
