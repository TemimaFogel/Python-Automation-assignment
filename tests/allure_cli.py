"""Resolve Allure CLI executable path for robust report generation (e.g. when PATH differs)."""

import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional


def _windows_candidate_paths() -> list[Path]:
    """Common Windows locations where Allure may be installed."""
    candidates: list[Path] = []
    userprofile = os.environ.get("USERPROFILE", "")
    localappdata = os.environ.get("LOCALAPPDATA", "")
    programdata = os.environ.get("ProgramData", "")
    if userprofile:
        # Scoop shims (allure.cmd or allure.ps1)
        candidates.append(Path(userprofile) / "scoop" / "shims" / "allure.cmd")
        candidates.append(Path(userprofile) / "scoop" / "shims" / "allure.ps1")
        candidates.append(Path(userprofile) / "scoop" / "apps" / "allure" / "current" / "bin" / "allure.bat")
        # Common user bin
        candidates.append(Path(userprofile) / "bin" / "allure.cmd")
        candidates.append(Path(userprofile) / "AppData" / "Local" / "Microsoft" / "WinGet" / "Links" / "allure.exe")
    if localappdata:
        candidates.append(Path(localappdata) / "Programs" / "allure" / "bin" / "allure.bat")
    if programdata:
        candidates.append(Path(programdata) / "scoop" / "shims" / "allure.cmd")
    # Chocolatey
    for prefix in [Path(os.environ.get("ProgramFiles", "C:\\Program Files")),
                   Path(os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"))]:
        if prefix.exists():
            candidates.append(prefix / "allure" / "bin" / "allure.bat")
    return [p for p in candidates if p.exists()]


def resolve_allure_cli() -> Optional[str]:
    """
    Resolve Allure CLI executable path.
    1. ALLURE_CLI_PATH env (if set and valid)
    2. shutil.which("allure")
    3. Common Windows locations (Scoop, user profile, etc.)
    Returns absolute path string or None if not found.
    """
    # 1. Explicit env
    explicit = os.environ.get("ALLURE_CLI_PATH", "").strip()
    if explicit:
        p = Path(explicit)
        if p.is_file():
            return str(p.resolve())
        if p.is_dir():
            for name in ("allure.bat", "allure.cmd", "allure.exe", "allure"):
                exe = p / name
                if exe.is_file():
                    return str(exe.resolve())
    # 2. PATH
    which = shutil.which("allure")
    if which:
        return which
    # 3. Windows candidate paths
    if os.name == "nt":
        for path in _windows_candidate_paths():
            try:
                if path.is_file():
                    return str(path.resolve())
            except OSError:
                continue
    return None


def verify_allure_executable(executable: str) -> bool:
    """Return True if the path runs successfully (e.g. allure --version)."""
    try:
        subprocess.run(
            [executable, "--version"],
            capture_output=True,
            check=True,
            timeout=5,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return False
