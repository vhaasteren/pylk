"""Core GUI-agnostic components for Pylk."""

from .backend_manager import BackendManager, BackendStatusManager
from .models.base_pulsar import BasePulsar
from .models.mock_pulsar import MockPulsar
from .models.pint_pulsar import PintPulsar
from .models.vela_pulsar import VelaPulsar

__version__ = "0.1.0"

__all__ = [
    "BasePulsar",
    "MockPulsar",
    "PintPulsar",
    "VelaPulsar",
    "BackendManager",
    "BackendStatusManager",
]
