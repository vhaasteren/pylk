"""Synthetic data generation for mock pulsar testing."""

from __future__ import annotations

from typing import Tuple

import numpy as np

from .mock_model import MockModel
from .mock_residuals import MockResiduals
from .mock_toas import MockTOAs


def generate_mock_pulsar_data(
    n_toas: int = 100, mjd_start: float = 54000.0, mjd_end: float = 60000.0, psr_name: str = "MOCK"
) -> Tuple[MockModel, MockTOAs, MockResiduals]:
    """Generate synthetic pulsar data for testing.

    Args:
        n_toas: Number of TOAs to generate (default: 100)
        mjd_start: Start MJD for TOAs (default: 54000.0)
        mjd_end: End MJD for TOAs (default: 60000.0)
        psr_name: Name of the mock pulsar (default: "MOCK")

    Returns:
        Tuple of (MockModel, MockTOAs, MockResiduals)
    """
    # Generate uniform TOAs across the time range
    mjds = np.linspace(mjd_start, mjd_end, n_toas)

    # Generate residuals using sine function: res = sin(TOA * π * 2 / 2000) * 1e-7
    residuals = np.sin(mjds * np.pi * 2 / 2000) * 1e-7

    # Generate constant errors: 1e-7 seconds
    errors = np.full(n_toas, 1e-7)

    # Create mock objects
    model = MockModel(psr_name)
    toas = MockTOAs(mjds, errors)
    residuals_obj = MockResiduals(residuals)

    return model, toas, residuals_obj


def generate_mock_residuals_payload(
    mjds: np.ndarray, residuals: np.ndarray, errors: np.ndarray
) -> dict[str, any]:
    """Generate residuals payload in the format expected by the GUI.

    Args:
        mjds: Array of MJDs
        residuals: Array of residuals in seconds
        errors: Array of errors in seconds

    Returns:
        Dictionary with keys: mjd, res, err, rms_us, n
    """
    # Convert residuals and errors to microseconds
    res_us = residuals * 1e6
    err_us = errors * 1e6

    # Calculate RMS in microseconds
    rms_us = float(np.sqrt(np.mean(res_us**2)))

    return {"mjd": mjds, "res": res_us, "err": err_us, "rms_us": rms_us, "n": len(mjds)}
