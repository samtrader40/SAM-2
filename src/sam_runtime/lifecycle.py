"""Cooperative process shutdown primitives shared by long-running SAM-2 services."""
from __future__ import annotations

import signal
from threading import Event


class ShutdownController:
    """One-way shutdown signal with interruptible waits."""

    def __init__(self) -> None:
        self._event = Event()

    @property
    def requested(self) -> bool:
        return self._event.is_set()

    @property
    def event(self) -> Event:
        return self._event

    def request(self, *_args) -> None:
        self._event.set()

    def install_signal_handlers(self) -> None:
        """Install SIGTERM/SIGINT handlers; call only from the main thread."""
        signal.signal(signal.SIGTERM, self.request)
        signal.signal(signal.SIGINT, self.request)

    def wait(self, seconds: float) -> bool:
        """Wait up to seconds; return True immediately when shutdown is requested."""
        return self._event.wait(max(0.0, seconds))
