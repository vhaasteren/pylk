"""Application factory for different GUI frameworks."""

from __future__ import annotations

from typing import Any

from .qt.widgets import MainWindow as QtMainWindow


class GuiFactory:
    """Factory for creating GUI components."""

    @staticmethod
    def create_main_window(
        testpulsar: bool = False,
        parfile: str | None = None,
        timfile: str | None = None,
        backend: str = "vela",
    ) -> Any:
        """Create a main window using the Qt framework.

        Args:
            testpulsar: Whether to load a mock pulsar for testing
            parfile: PAR file to load on startup (optional)
            timfile: TIM file to load on startup (optional)
            backend: Backend to use (vela, pint, mock)

        Returns:
            Qt main window instance
        """
        return QtMainWindow(
            testpulsar=testpulsar, parfile=parfile, timfile=timfile, backend=backend
        )
