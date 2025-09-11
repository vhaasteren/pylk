"""Abstract base class for controllers."""

from abc import ABC, abstractmethod
from typing import Any


class ControllerInterface(ABC):
    """Abstract base class for all controllers in the core layer."""

    @abstractmethod
    def is_active(self) -> bool:
        """Check if the controller is active."""
        pass

    @abstractmethod
    def reset(self) -> None:
        """Reset the controller to initial state."""
        pass

    @abstractmethod
    def get_state(self) -> dict[str, Any]:
        """Get the current controller state."""
        pass
