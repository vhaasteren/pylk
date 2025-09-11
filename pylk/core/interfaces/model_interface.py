"""Abstract base class for models."""

from abc import ABC, abstractmethod
from typing import Any


class ModelInterface(ABC):
    """Abstract base class for all models in the core layer."""

    @abstractmethod
    def is_loaded(self) -> bool:
        """Check if the model has loaded data."""
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all loaded data."""
        pass

    @abstractmethod
    def get_data(self) -> Any:
        """Get the current data."""
        pass
