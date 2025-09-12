"""Core interfaces for GUI-agnostic components."""

from .controller_interface import ControllerInterface
from .model_interface import ModelInterface

__all__ = ["ModelInterface", "ControllerInterface"]
