"""Mock PINT TOAs for testing purposes."""

from __future__ import annotations

from typing import Any

import numpy as np


class MockTOAs:
    """Mock PINT TOAs that satisfies the PINT interface requirements.

    This class provides a minimal implementation of the PINT TOAs interface
    needed for the Pylk GUI to function with synthetic data.
    """

    def __init__(self, mjds: np.ndarray, errors: np.ndarray) -> None:
        """Initialize the mock TOAs.

        Args:
            mjds: Array of Modified Julian Days
            errors: Array of TOA errors in seconds
        """
        self._mjds = np.asarray(mjds)
        self._errors = np.asarray(errors)

        if len(self._mjds) != len(self._errors):
            raise ValueError("MJDs and errors arrays must have the same length")

    def get_mjds(self) -> Any:
        """Get MJDs as a PINT-compatible object.

        Returns:
            Object with .value attribute containing the MJD array
        """
        return type("MJD", (), {"value": self._mjds})()

    def get_errors(self) -> Any:
        """Get TOA errors as a PINT-compatible object.

        Returns:
            Object with .value attribute and .to() method for unit conversion
        """
        errors = self._errors  # Capture errors in closure

        def to_unit(self, unit):
            # Convert errors to the requested unit
            if unit == "us":
                return type("Unit", (), {"value": errors * 1e6})()
            elif unit == "s":
                return type("Unit", (), {"value": errors})()
            else:
                # For other units, return as-is (this is a mock)
                return type("Unit", (), {"value": errors})()

        return type("Error", (), {"value": errors, "to": to_unit})()

    def __len__(self) -> int:
        """Return the number of TOAs."""
        return len(self._mjds)

    def __getitem__(self, mask: np.ndarray) -> MockTOAs:
        """Support boolean indexing like PINT TOAs.

        Args:
            mask: Boolean array for selecting TOAs

        Returns:
            New MockTOAs instance with selected TOAs
        """
        if not isinstance(mask, np.ndarray) or mask.dtype != bool:
            raise TypeError("Index must be a boolean array")

        if len(mask) != len(self._mjds):
            raise ValueError("Mask length must match number of TOAs")

        return MockTOAs(self._mjds[mask], self._errors[mask])

    def __str__(self) -> str:
        """String representation of the mock TOAs."""
        return f"MockTOAs(n_toas={len(self._mjds)})"

    def __repr__(self) -> str:
        """Detailed string representation of the mock TOAs."""
        return f"MockTOAs(mjds={self._mjds}, errors={self._errors})"
