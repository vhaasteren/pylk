"""Core interfaces for GUI-agnostic components."""

from .controller_interface import ControllerInterface
from .model_interface import ModelInterface
from .signal_interface import SignalInterface

__all__ = ["ModelInterface", "ControllerInterface", "SignalInterface"]
