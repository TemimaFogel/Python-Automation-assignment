"""Load scenarios from data/scenarios.json (or given path)."""

import json
import os
from pathlib import Path
from typing import List, Optional

from src.models.types import Scenario, ScenariosFile

DEFAULT_SCENARIOS_PATH = Path(os.getcwd()) / "data" / "scenarios.json"


def load_scenarios(file_path: Optional[str] = None) -> List[Scenario]:
    if file_path is None:
        to_read = DEFAULT_SCENARIOS_PATH
    elif os.path.isabs(file_path):
        to_read = Path(file_path)
    else:
        to_read = Path(os.getcwd()) / file_path
    try:
        raw = to_read.read_text(encoding="utf-8")
        data: ScenariosFile = json.loads(raw)
        if not data.get("scenarios") or not isinstance(data["scenarios"], list):
            return []
        return data["scenarios"]
    except FileNotFoundError as e:
        raise FileNotFoundError(
            f"Scenarios file not found: {to_read}. Default: {DEFAULT_SCENARIOS_PATH}"
        ) from e
    except Exception as e:
        raise RuntimeError(f"Failed to load scenarios from {to_read}: {e}") from e
