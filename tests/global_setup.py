"""Generate run ID, create per-run report folders, write run context to disk."""

import json
import os
import random
from datetime import datetime
from pathlib import Path


def generate_run_id() -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")[:14]
    r = "".join(random.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=6))
    return f"{timestamp}_{r}"


def global_setup() -> None:
    run_id = os.environ.get("PLAYWRIGHT_RUN_ID") or generate_run_id()
    reports_root = Path.cwd() / "reports"
    run_root = reports_root / run_id
    playwright_dir = run_root / "playwright"
    artifacts_dir = run_root / "artifacts"
    screenshots_dir = artifacts_dir / "screenshots"
    traces_dir = artifacts_dir / "traces"
    allure_results_dir = run_root / "allure-results"

    reports_root.mkdir(parents=True, exist_ok=True)
    playwright_dir.mkdir(parents=True, exist_ok=True)
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    traces_dir.mkdir(parents=True, exist_ok=True)
    allure_results_dir.mkdir(parents=True, exist_ok=True)

    artifact_root_path = str(artifacts_dir.resolve())
    run_context = {
        "runId": run_id,
        "artifactRootPath": artifact_root_path,
        "playwrightDir": str(playwright_dir.resolve()),
    }

    run_context_file = reports_root / ".run-context.json"
    run_context_file.write_text(json.dumps(run_context, indent=2), encoding="utf-8")
