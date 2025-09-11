"""Mock classes for PINT structures to enable testing without real pulsar data."""

from .data_generator import generate_mock_pulsar_data
from .mock_model import MockModel
from .mock_residuals import MockResiduals
from .mock_toas import MockTOAs

__all__ = ["MockModel", "MockTOAs", "MockResiduals", "generate_mock_pulsar_data"]
