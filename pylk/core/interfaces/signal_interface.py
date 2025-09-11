"""Abstract base class for signal handling."""

from abc import ABC, abstractmethod
from typing import Any, Callable


class SignalInterface(ABC):
    """Abstract base class for signal handling in the core layer."""

    @abstractmethod
    def connect(self, signal_name: str, callback: Callable[..., None]) -> None:
        """Connect a signal to a callback function."""
        pass

    @abstractmethod
    def disconnect(self, signal_name: str, callback: Callable[..., None]) -> None:
        """Disconnect a signal from a callback function."""
        pass

    @abstractmethod
    def emit(self, signal_name: str, *args: Any) -> None:
        """Emit a signal with the given arguments."""
        pass
