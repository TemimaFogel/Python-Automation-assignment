"""Save screenshots and traces under the per-run artifact root."""

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from playwright.sync_api import Page


class ArtifactService:
    def __init__(self, artifact_root_path: str) -> None:
        self._artifact_root_path = artifact_root_path

    def start_trace(self, page: "Page") -> None:
        """Start tracing on the page's context. Call save_trace later to stop and save."""
        if page.is_closed():
            return
        try:
            page.context.tracing.start(screenshots=True, snapshots=True)
        except Exception as err:
            print("[ArtifactService] Trace start failed:", err)

    def save_trace(self, page: "Page", slug: str) -> str:
        """Stop tracing and save to artifact dir. No-op if trace was not started."""
        if page.is_closed():
            print("[ArtifactService] Skipping trace (page closed):", slug)
            return ""
        try:
            dir_path = Path(self._artifact_root_path) / "traces"
            dir_path.mkdir(parents=True, exist_ok=True)
            file_path = dir_path / f"{slug}.zip"
            page.context.tracing.stop(path=str(file_path))
            return str(file_path.resolve())
        except Exception as err:
            print("[ArtifactService] Trace save failed (page/context may be closed):", slug, err)
            return ""

    def save_screenshot(self, page: "Page", slug: str) -> str:
        if page.is_closed():
            print("[ArtifactService] Skipping screenshot (page closed):", slug)
            return ""
        try:
            dir_path = Path(self._artifact_root_path) / "screenshots"
            dir_path.mkdir(parents=True, exist_ok=True)
            file_path = dir_path / f"{slug}.png"
            page.screenshot(path=str(file_path))
            return str(file_path.resolve())
        except Exception as err:
            print("[ArtifactService] Screenshot failed (page/context may be closed):", slug, err)
            return ""
