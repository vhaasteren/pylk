"""Application factory for different GUI frameworks."""

from __future__ import annotations

from typing import Any

from .qt.widgets import MainWindow as QtMainWindow


class GuiFactory:
    """Factory for creating GUI components."""

    @staticmethod
    def create_main_window(gui_framework: str = "qt", testpulsar: bool = False) -> Any:
        """Create a main window for the specified GUI framework.

        Args:
            gui_framework: The GUI framework to use ("qt", "tkinter", etc.)
            testpulsar: Whether to load a mock pulsar for testing

        Returns:
            Main window instance for the specified framework

        Raises:
            ValueError: If the GUI framework is not supported
        """
        if gui_framework.lower() == "qt":
            return QtMainWindow(testpulsar=testpulsar)
        elif gui_framework.lower() == "tkinter":
            raise NotImplementedError("Tkinter GUI not yet implemented")
        else:
            raise ValueError(f"Unsupported GUI framework: {gui_framework}")

    @staticmethod
    def get_supported_frameworks() -> list[str]:
        """Get list of supported GUI frameworks.

        Returns:
            List of supported GUI framework names
        """
        return ["qt"]  # Add more as they are implemented
