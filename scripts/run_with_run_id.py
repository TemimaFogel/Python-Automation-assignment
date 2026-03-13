"""Set PLAYWRIGHT_RUN_ID and run pytest so reports go to a per-run folder."""

import os
import random
import subprocess
import sys
import webbrowser
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tests.allure_cli import resolve_allure_cli, verify_allure_executable


def generate_run_id() -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")[:14]
    r = "".join(random.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=6))
    return f"{timestamp}_{r}"


def _generate_allure_report(report_dir: Path) -> None:
    allure_results = report_dir / "allure-results"
    playwright_dir = report_dir / "playwright"
    if not allure_results.exists() or not any(allure_results.iterdir()):
        return
    allure_exe = resolve_allure_cli()
    if allure_exe and not verify_allure_executable(allure_exe):
        allure_exe = None
    if not allure_exe:
        print("Allure CLI not found; set ALLURE_CLI_PATH or install Allure CLI. See README Troubleshooting.")
        return
    playwright_dir = playwright_dir.resolve()
    allure_results = allure_results.resolve()
    playwright_dir.mkdir(parents=True, exist_ok=True)
    cmd = [allure_exe, "generate", str(allure_results), "-o", str(playwright_dir), "--clean"]
    gen = subprocess.run(cmd, cwd=str(report_dir.parent.parent), timeout=120, capture_output=True, text=True)
    if gen.returncode != 0:
        err = (gen.stderr or gen.stdout or "").strip()
        print(f"Allure generate failed (exit {gen.returncode}): {err[:500]}")
        return
    index_html = playwright_dir / "index.html"
    if not index_html.exists():
        return
    run_id = report_dir.name
    print(f"Visual report generated at: reports/{run_id}/playwright/index.html")
    if os.environ.get("PLAYWRIGHT_ALLURE_OPEN", "").strip().lower() in ("1", "true", "yes"):
        try:
            webbrowser.open(index_html.as_uri())
        except Exception:
            pass


def main() -> int:
    run_id = os.environ.get("PLAYWRIGHT_RUN_ID") or generate_run_id()
    env = os.environ.copy()
    env["PLAYWRIGHT_RUN_ID"] = run_id
    env["PLAYWRIGHT_RUN_VIA_SCRIPT"] = "1"

    project_root = Path(__file__).resolve().parent.parent
    report_dir = project_root / "reports" / run_id
    report_dir.mkdir(parents=True, exist_ok=True)
    html_path = report_dir / "report.html"
    allure_results_dir = report_dir / "allure-results"
    allure_results_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable, "-m", "pytest", "tests/test_shopping_flow.py",
        "--html", str(html_path),
        "--self-contained-html",
        "--alluredir", str(allure_results_dir),
        *sys.argv[1:],
    ]

    result = subprocess.run(cmd, env=env, cwd=project_root)
    _generate_allure_report(report_dir)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
