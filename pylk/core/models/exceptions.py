"""
Common exception classes for pulsar backends.

This module provides standardized exception classes used across all
pulsar backends for consistent error handling and user experience.
"""

from typing import Any, Optional


class PulsarBackendError(Exception):
    """
    Standard backend error with optional recovery suggestion.

    This exception is raised when backend-specific operations fail,
    such as data loading, model creation, or fitting operations.

    Args:
        message: Primary error message
        suggestion: Optional recovery suggestion for the user
        backend: Name of the backend that raised the error
    """

    def __init__(self, message: str, suggestion: Optional[str] = None, backend: str = "Unknown"):
        super().__init__(message)
        self.suggestion = suggestion
        self.backend = backend

    def __str__(self) -> str:
        msg = super().__str__()
        if self.suggestion:
            msg += f"\nSuggestion: {self.suggestion}"
        return msg


class PulsarParameterError(Exception):
    """
    Standard parameter error with context information.

    This exception is raised when parameter operations fail,
    such as setting invalid values or accessing non-existent parameters.

    Args:
        message: Primary error message
        param_name: Name of the parameter that caused the error
        value: Value that caused the error (if applicable)
        backend: Name of the backend that raised the error
    """

    def __init__(
        self,
        message: str,
        param_name: Optional[str] = None,
        value: Any = None,
        backend: str = "Unknown",
    ):
        super().__init__(message)
        self.param_name = param_name
        self.value = value
        self.backend = backend

    def __str__(self) -> str:
        msg = super().__str__()
        if self.param_name:
            msg += f" (parameter: {self.param_name})"
        if self.value is not None:
            msg += f" (value: {self.value})"
        return msg
