"""Structured logging interface and default print implementation."""

from typing import Any, Dict, Optional

LogMeta = Dict[str, Any]


class Logger:
    def info(self, message: str, meta: Optional[LogMeta] = None) -> None:
        raise NotImplementedError

    def warn(self, message: str, meta: Optional[LogMeta] = None) -> None:
        raise NotImplementedError

    def error(self, message: str, meta: Optional[LogMeta] = None) -> None:
        raise NotImplementedError

    def debug(self, message: str, meta: Optional[LogMeta] = None) -> None:
        raise NotImplementedError


class DefaultLogger(Logger):
    def info(self, message: str, meta: Optional[LogMeta] = None) -> None:
        print("[INFO]", message, meta or "")

    def warn(self, message: str, meta: Optional[LogMeta] = None) -> None:
        print("[WARN]", message, meta or "")

    def error(self, message: str, meta: Optional[LogMeta] = None) -> None:
        print("[ERROR]", message, meta or "")

    def debug(self, message: str, meta: Optional[LogMeta] = None) -> None:
        print("[DEBUG]", message, meta or "")
