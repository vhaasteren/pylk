"""Application factory for different GUI frameworks."""

from __future__ import annotations

from typing import Any

from .qt.widgets import MainWindow as QtMainWindow


class GuiFactory:
    """Factory for creating GUI components."""

    @staticmethod
    def create_main_window(testpulsar: bool = False) -> Any:
        """Create a main window using the Qt framework.

        Args:
            testpulsar: Whether to load a mock pulsar for testing

        Returns:
            Qt main window instance
        """
        return QtMainWindow(testpulsar=testpulsar)
