"""
Backend management and status display for pylk.

This module provides classes for managing different pulsar backends
and updating the status bar with backend information.
"""

from typing import Callable, Optional


class BackendStatusManager:
    """Manages backend status display across the application"""

    def __init__(self, status_bar=None):
        """Initialize the status manager with optional status bar"""
        self.status_bar = status_bar
        self._backend_callbacks = []

    def register_backend_callback(self, callback: Callable[[str, str], None]):
        """Register a callback for backend changes"""
        self._backend_callbacks.append(callback)

    def update_backend_status(self, backend_name: str, backend_type: str):
        """Update status bar and notify all registered callbacks"""
        # Update status bar if available
        if self.status_bar:
            self.status_bar.showMessage(f"Backend: {backend_name} ({backend_type})")

        # Notify all registered callbacks
        for callback in self._backend_callbacks:
            callback(backend_name, backend_type)


class BackendManager:
    """Manages backend selection and creation"""

    def __init__(self, status_manager: Optional[BackendStatusManager] = None):
        """Initialize backend manager with optional status manager"""
        self.status_manager = status_manager or BackendStatusManager()

    def create_backend(self, backend_type: str, par_input, tim_input, **kwargs):
        """Create appropriate backend based on type"""
        # Add status manager to kwargs
        kwargs["status_manager"] = self.status_manager

        if backend_type == "vela":
            from .models.vela_pulsar import VelaPulsar

            return VelaPulsar(par_input, tim_input, **kwargs)
        elif backend_type == "pint":
            from .models.pint_pulsar import PintPulsar

            return PintPulsar(par_input, tim_input, **kwargs)
        elif backend_type == "mock":
            from .models.mock_pulsar import MockPulsar

            return MockPulsar(par_input, tim_input, **kwargs)
        else:
            raise ValueError(f"Unknown backend type: {backend_type}")
