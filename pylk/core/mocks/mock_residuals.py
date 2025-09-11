"""Mock PINT residuals for testing purposes."""

from __future__ import annotations

from typing import Any

import numpy as np


class MockResiduals:
    """Mock PINT residuals that satisfies the PINT interface requirements.

    This class provides a minimal implementation of the PINT residuals interface
    needed for the Pylk GUI to function with synthetic data.
    """

    def __init__(self, residuals: np.ndarray) -> None:
        """Initialize the mock residuals.

        Args:
            residuals: Array of timing residuals in seconds
        """
        self._residuals = np.asarray(residuals)

    @property
    def time_resids(self) -> Any:
        """Get time residuals as a PINT-compatible object.

        Returns:
            Object with .to() method for unit conversion
        """
        residuals = self._residuals  # Capture the residuals in closure

        def to_unit(self, unit):
            # Convert residuals to the requested unit
            if unit == "us":
                return type("Unit", (), {"value": residuals * 1e6})()
            elif unit == "s":
                return type("Unit", (), {"value": residuals})()
            else:
                # For other units, return as-is (this is a mock)
                return type("Unit", (), {"value": residuals})()

        return type("TimeResids", (), {"to": to_unit})()

    def __str__(self) -> str:
        """String representation of the mock residuals."""
        return f"MockResiduals(n_residuals={len(self._residuals)})"

    def __repr__(self) -> str:
        """Detailed string representation of the mock residuals."""
        return f"MockResiduals(residuals={self._residuals})"
