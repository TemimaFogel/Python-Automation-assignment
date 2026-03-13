"""Pytest config: global setup and fixtures for Playwright."""

import os
import subprocess
import webbrowser
from pathlib import Path

import pytest

from tests.allure_cli import resolve_allure_cli, verify_allure_executable
from tests.global_setup import global_setup, generate_run_id
from tests.run_context import get_run_context


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config) -> None:
    if not os.environ.get("PLAYWRIGHT_RUN_ID"):
        os.environ["PLAYWRIGHT_RUN_ID"] = generate_run_id()
    global_setup()
    ctx = get_run_context()
    if not ctx:
        return
    run_id = ctx.get("runId")
    if not run_id:
        return
    report_dir = Path("reports") / run_id
    report_dir.mkdir(parents=True, exist_ok=True)
    if getattr(config.option, "htmlpath", None) == "report.html" or getattr(config.option, "htmlpath", None) is None:
        html_path = report_dir / "report.html"
        if hasattr(config.option, "htmlpath"):
            config.option.htmlpath = str(html_path)
        if hasattr(config.option, "self_contained_html"):
            config.option.self_contained_html = True
    allure_report_dir = getattr(config.option, "allure_report_dir", None)
    if allure_report_dir is None or (run_id not in str(allure_report_dir)):
        allure_results = report_dir / "allure-results"
        allure_results.mkdir(parents=True, exist_ok=True)
        if hasattr(config.option, "allure_report_dir"):
            config.option.allure_report_dir = str(allure_results.resolve())


def _attach_failure_artifacts(report) -> None:
    """Attach latest screenshot and trace from per-run artifacts to Allure on test failure."""
    try:
        import allure
    except ImportError:
        return
    ctx = get_run_context()
    if not ctx:
        return
    root = ctx.get("artifactRootPath")
    if not root:
        return
    root_path = Path(root)
    screenshots_dir = root_path / "screenshots"
    traces_dir = root_path / "traces"
    if screenshots_dir.exists():
        screenshots = sorted(screenshots_dir.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
        for p in screenshots[:3]:
            try:
                allure.attach.file(str(p), name=p.name, attachment_type=allure.attachment_type.PNG)
            except Exception:
                pass
    if traces_dir.exists():
        traces = sorted(traces_dir.glob("*.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
        for p in traces[:1]:
            try:
                allure.attach.file(str(p), name=p.name, attachment_type=allure.attachment_type.ZIP)
            except Exception:
                pass


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        _attach_failure_artifacts(report)


def _generate_allure_report_after_session() -> None:
    """Generate static Allure HTML report after session when not run via script."""
    try:
        _generate_allure_report_after_session_impl()
    except Exception:
        pass  # Do not fail the test run


def _generate_allure_report_after_session_impl() -> None:
    if os.environ.get("PLAYWRIGHT_RUN_VIA_SCRIPT"):
        return
    ctx = get_run_context()
    if not ctx:
        return
    run_id = ctx.get("runId")
    if not run_id:
        return
    report_dir = (Path("reports") / run_id).resolve()
    allure_results = report_dir / "allure-results"
    allure_report_dir = report_dir / "playwright"
    if not allure_results.exists() or not any(allure_results.iterdir()):
        return
    allure_exe = resolve_allure_cli()
    if allure_exe and not verify_allure_executable(allure_exe):
        allure_exe = None
    if not allure_exe:
        print(
            "Allure CLI not found; install Allure CLI or set ALLURE_CLI_PATH. "
            f"Manual: allure generate {allure_results} -o {allure_report_dir} --clean"
        )
        return
    allure_report_dir.mkdir(parents=True, exist_ok=True)
    allure_results = allure_results.resolve()
    allure_report_dir = allure_report_dir.resolve()
    cmd = [allure_exe, "generate", str(allure_results), "-o", str(allure_report_dir), "--clean"]
    gen = subprocess.run(cmd, cwd=str(report_dir.parent.parent), timeout=120, capture_output=True, text=True)
    if gen.returncode != 0:
        err = (gen.stderr or gen.stdout or "").strip()
        print(f"Allure generate failed (exit {gen.returncode}): {err[:500]}")
        return
    index_html = allure_report_dir / "index.html"
    if not index_html.exists():
        return
    print(f"Visual report generated at: reports/{run_id}/playwright/index.html")
    if os.environ.get("PLAYWRIGHT_ALLURE_OPEN", "").strip().lower() in ("1", "true", "yes"):
        try:
            webbrowser.open(index_html.as_uri())
        except Exception:
            pass


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    if hasattr(session.config, "workerinput"):
        return
    _generate_allure_report_after_session()


@pytest.fixture(scope="session")
def artifact_root_path() -> str | None:
    ctx = get_run_context()
    return ctx.get("artifactRootPath") if ctx else None


@pytest.fixture
def run_context():
    return get_run_context()
