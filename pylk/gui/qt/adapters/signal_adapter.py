"""Qt signal adapter for core signal interface."""

from __future__ import annotations

from typing import Any, Callable

from qtpy.QtCore import QObject, Signal


class QtSignalAdapter(QObject):
    """Qt-specific implementation of SignalInterface."""

    # Define all possible signals as class attributes
    modelChanged = Signal(object)  # Allow any arguments
    toasChanged = Signal(object)
    residualsChanged = Signal(dict)
    projectLoaded = Signal(object)
    projectClosed = Signal(object)

    def __init__(self, parent: QObject | None = None) -> None:
        """Initialize the Qt signal adapter."""
        super().__init__(parent)
        self._signal_map: dict[str, Signal] = {
            "modelChanged": self.modelChanged,
            "toasChanged": self.toasChanged,
            "residualsChanged": self.residualsChanged,
            "projectLoaded": self.projectLoaded,
            "projectClosed": self.projectClosed,
        }

    def connect(self, signal_name: str, callback: Callable[..., None]) -> None:
        """Connect a signal to a callback function."""
        if signal_name in self._signal_map:
            signal = self._signal_map[signal_name]
            signal.connect(callback)

    def disconnect(self, signal_name: str, callback: Callable[..., None]) -> None:
        """Disconnect a signal from a callback function."""
        if signal_name in self._signal_map:
            signal = self._signal_map[signal_name]
            signal.disconnect(callback)

    def emit(self, signal_name: str, *args: Any) -> None:
        """Emit a signal with the given arguments."""
        if signal_name in self._signal_map:
            signal = self._signal_map[signal_name]
            if args:
                # For signals that expect arguments, emit with the first argument
                signal.emit(args[0] if len(args) == 1 else args)
            else:
                # For signals that expect no arguments, emit None
                signal.emit(None)
