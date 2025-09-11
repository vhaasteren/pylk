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
    selectionChanged = Signal(object)  # Boolean array of selected TOAs
    projectLoaded = Signal(object)
    projectClosed = Signal(object)

    def __init__(self, parent: QObject | None = None) -> None:
        """Initialize the Qt signal adapter."""
        super().__init__(parent)
        self._signal_map: dict[str, Signal] = {
            "modelChanged": self.modelChanged,
            "toasChanged": self.toasChanged,
            "residualsChanged": self.residualsChanged,
            "selectionChanged": self.selectionChanged,
            "projectLoaded": self.projectLoaded,
            "projectClosed": self.projectClosed,
        }
        # Store connected callbacks for direct calling
        self._callbacks: dict[str, list[Callable[..., None]]] = {
            "modelChanged": [],
            "toasChanged": [],
            "residualsChanged": [],
            "selectionChanged": [],
            "projectLoaded": [],
            "projectClosed": [],
        }

    def connect(self, signal_name: str, callback: Callable[..., None]) -> None:
        """Connect a signal to a callback function."""
        print(
            f"DEBUG: SignalAdapter.connect called with signal_name='{signal_name}', callback={callback}"
        )
        if signal_name in self._signal_map:
            signal = self._signal_map[signal_name]
            print("DEBUG: SignalAdapter.connect - found signal, connecting to callback")
            signal.connect(callback)
            # Also store the callback for direct calling
            if signal_name in self._callbacks:
                self._callbacks[signal_name].append(callback)
                print(
                    f"DEBUG: SignalAdapter.connect - stored callback, total callbacks: {len(self._callbacks[signal_name])}"
                )
            print("DEBUG: SignalAdapter.connect - connection established")
        else:
            print(f"DEBUG: SignalAdapter.connect - signal '{signal_name}' not found in signal_map")

    def disconnect(self, signal_name: str, callback: Callable[..., None]) -> None:
        """Disconnect a signal from a callback function."""
        if signal_name in self._signal_map:
            signal = self._signal_map[signal_name]
            signal.disconnect(callback)

    def emit(self, signal_name: str, *args: Any) -> None:
        """Emit a signal with the given arguments."""
        print(
            f"DEBUG: SignalAdapter.emit called with signal_name='{signal_name}', args={len(args)}"
        )
        if signal_name in self._signal_map:
            signal = self._signal_map[signal_name]
            print(
                f"DEBUG: SignalAdapter.emit - found signal, emitting. Signal type: {type(signal)}"
            )
            print(
                f"DEBUG: SignalAdapter.emit - signal receivers: {len(signal.receivers()) if hasattr(signal, 'receivers') else 'unknown'}"
            )

            # Call the Qt signal's emit method - this should trigger connected callbacks
            if args:
                # For signals that expect arguments, emit with the first argument
                print(
                    f"DEBUG: SignalAdapter.emit - emitting with args: {args[0] if len(args) == 1 else args}"
                )
                signal.emit(args[0] if len(args) == 1 else args)
            else:
                # For signals that expect no arguments, emit None
                print("DEBUG: SignalAdapter.emit - emitting with no args")
                signal.emit(None)

            # Note: Qt signal emit should trigger connected callbacks automatically

            print("DEBUG: SignalAdapter.emit - signal emission completed")
        else:
            print(f"DEBUG: SignalAdapter.emit - signal '{signal_name}' not found in signal_map")
