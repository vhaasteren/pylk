"""Mock PINT timing model for testing purposes."""

from __future__ import annotations


class MockModel:
    """Mock PINT timing model that satisfies the PINT interface requirements.

    This class provides a minimal implementation of the PINT timing model interface
    needed for the Pylk GUI to function with synthetic data.
    """

    def __init__(self, psr_name: str = "MOCK") -> None:
        """Initialize the mock model.

        Args:
            psr_name: Name of the mock pulsar (default: "MOCK")
        """
        # Create a mock PSR attribute that mimics PINT's model.PSR.value
        self.PSR = type("PSR", (), {"value": psr_name})()

        # Add other minimal attributes that might be accessed
        # These are set to None or empty values to avoid errors
        self.params = None
        self.F0 = None
        self.F1 = None
        self.PEPOCH = None

    def __str__(self) -> str:
        """String representation of the mock model."""
        return f"MockModel(PSR={self.PSR.value})"

    def __repr__(self) -> str:
        """Detailed string representation of the mock model."""
        return f"MockModel(psr_name='{self.PSR.value}')"
