"""Tests for core PulsarModel."""

from unittest.mock import Mock, patch

import pytest

from pylk.core.interfaces.signal_interface import SignalInterface
from pylk.core.models.pulsar import PulsarModel


class MockSignalHandler(SignalInterface):
    """Mock signal handler for testing."""

    def __init__(self) -> None:
        self.signals: list[tuple[str, tuple]] = []

    def connect(self, signal_name: str, callback: object) -> None:
        """Mock connect method."""
        pass

    def disconnect(self, signal_name: str, callback: object) -> None:
        """Mock disconnect method."""
        pass

    def emit(self, signal_name: str, *args: object) -> None:
        """Mock emit method."""
        self.signals.append((signal_name, args))


class TestCorePulsarModel:
    """Test core PulsarModel functionality."""

    def test_initialization(self) -> None:
        """Test model initialization."""
        model = PulsarModel()
        assert not model.is_loaded()
        assert model.get_data()["model"] is None
        assert model.get_data()["toas"] is None

    def test_initialization_with_signal_handler(self) -> None:
        """Test model initialization with signal handler."""
        signal_handler = MockSignalHandler()
        model = PulsarModel(signal_handler)
        assert model._signal_handler is signal_handler

    def test_clear(self) -> None:
        """Test clearing model data."""
        model = PulsarModel()
        # Set some dummy data
        model._model = "dummy_model"
        model._toas = "dummy_toas"
        model._par_path = "dummy.par"
        model._tim_path = "dummy.tim"

        model.clear()

        assert model._model is None
        assert model._toas is None
        assert model._par_path is None
        assert model._tim_path is None
        assert not model.is_loaded()

    def test_get_data(self) -> None:
        """Test getting model data."""
        model = PulsarModel()
        model._model = "test_model"
        model._toas = "test_toas"
        model._par_path = "test.par"
        model._tim_path = "test.tim"

        data = model.get_data()
        assert data["model"] == "test_model"
        assert data["toas"] == "test_toas"
        assert data["par_path"] == "test.par"
        assert data["tim_path"] == "test.tim"

    def test_hash_methods_empty(self) -> None:
        """Test hash methods when no data is loaded."""
        model = PulsarModel()
        assert model.hash_model_params() == ""
        assert model.hash_toas() == ""
        assert model.hash_residuals() == ""

    @patch("pylk.core.models.pulsar.PINT_AVAILABLE", False)
    def test_load_without_pint(self) -> None:
        """Test load method when PINT is not available."""
        model = PulsarModel()
        with pytest.raises(ImportError, match="PINT is not available"):
            model.load("test.par", "test.tim")

    @patch("pylk.core.models.pulsar.PINT_AVAILABLE", True)
    @patch("pylk.core.models.pulsar.get_model_and_toas")
    def test_load_success(self, mock_get_model_and_toas: Mock) -> None:
        """Test successful loading."""
        # Mock PINT response
        mock_model = Mock()
        mock_model.PSR.value = "J1234+5678"
        mock_toas = Mock()
        mock_toas.__len__ = Mock(return_value=100)
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        signal_handler = MockSignalHandler()
        model = PulsarModel(signal_handler)

        model.load("test.par", "test.tim")

        assert model.is_loaded()
        assert model.model == mock_model
        assert model.toas == mock_toas
        assert model.par_path == "/workspaces/pylk/test.par"
        assert model.tim_path == "/workspaces/pylk/test.tim"

        # Check that signals were emitted
        signal_names = [signal[0] for signal in signal_handler.signals]
        assert "modelChanged" in signal_names
        assert "toasChanged" in signal_names

    @patch("pylk.core.models.pulsar.PINT_AVAILABLE", True)
    @patch("pylk.core.models.pulsar.get_model_and_toas")
    def test_load_failure(self, mock_get_model_and_toas: Mock) -> None:
        """Test loading failure."""
        mock_get_model_and_toas.side_effect = Exception("Load failed")

        model = PulsarModel()

        with pytest.raises(Exception, match="Load failed"):
            model.load("test.par", "test.tim")

        # Model should be cleared after failure
        assert not model.is_loaded()

    def test_compute_prefit_residuals_not_loaded(self) -> None:
        """Test compute_prefit_residuals when no data is loaded."""
        model = PulsarModel()
        result = model.compute_prefit_residuals()
        assert result == {}

    @patch("pylk.core.models.pulsar.PINT_AVAILABLE", True)
    @patch("pylk.core.models.pulsar.Residuals")
    def test_compute_prefit_residuals_success(self, mock_residuals: Mock) -> None:
        """Test successful residuals computation."""
        import numpy as np

        # Mock model and TOAs
        mock_model = Mock()
        mock_toas = Mock()
        mock_toas.get_mjds.return_value.value = np.array([50000.0, 50001.0])
        mock_toas.get_errors.return_value.to.return_value.value = np.array([1.0, 2.0])

        # Mock residuals
        mock_residuals_obj = Mock()
        mock_residuals_obj.time_resids.to.return_value.value = np.array([0.5, 1.5])
        mock_residuals.return_value = mock_residuals_obj

        model = PulsarModel()
        model._model = mock_model
        model._toas = mock_toas

        signal_handler = MockSignalHandler()
        model._signal_handler = signal_handler

        result = model.compute_prefit_residuals()

        assert "mjd" in result
        assert "res" in result
        assert "err" in result
        assert "rms_us" in result
        assert "n" in result
        assert result["n"] == 2

        # Check that signal was emitted
        signal_names = [signal[0] for signal in signal_handler.signals]
        assert "residualsChanged" in signal_names
