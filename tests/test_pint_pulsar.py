"""
Unit tests for PintPulsar class.

Tests the PINT integration and error handling functionality.
"""

from io import StringIO
from unittest.mock import Mock, patch

import pytest

from pylk.core.models.pint_pulsar import PintPulsar


class TestPintPulsarInitialization:
    """Test PintPulsar initialization with different input types."""

    @patch("pint.models.get_model_and_toas")
    def test_init_with_strings(self, mock_get_model_and_toas):
        """Test initialization with string content."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR content", tim_content="TIM content")

        assert pulsar.model == mock_model
        assert pulsar.toas == mock_toas
        mock_get_model_and_toas.assert_called_once()

    @patch("pint.models.get_model_and_toas")
    def test_init_with_paths(self, mock_get_model_and_toas):
        """Test initialization with file paths."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_path="test.par", tim_path="test.tim")

        assert pulsar.model == mock_model
        assert pulsar.toas == mock_toas
        mock_get_model_and_toas.assert_called_once()

    @patch("pint.models.get_model_and_toas")
    def test_init_with_file_like(self, mock_get_model_and_toas):
        """Test initialization with file-like objects."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        par_file = StringIO("PAR content")
        tim_file = StringIO("TIM content")
        pulsar = PintPulsar(par_file=par_file, tim_file=tim_file)

        assert pulsar.model == mock_model
        assert pulsar.toas == mock_toas
        mock_get_model_and_toas.assert_called_once()

    def test_init_without_required_args(self):
        """Test initialization without required arguments raises ValueError."""
        with pytest.raises(
            ValueError,
            match="Must provide either content strings, file paths, or file-like objects",
        ):
            PintPulsar()

    def test_init_with_mixed_args(self):
        """Test initialization with mixed arguments raises ValueError."""
        with pytest.raises(
            ValueError,
            match="Must provide either content strings, file paths, or file-like objects",
        ):
            PintPulsar(par_content="PAR", tim_path="test.tim")


class TestPintPulsarProperties:
    """Test PintPulsar property access."""

    @patch("pint.models.get_model_and_toas")
    def test_model_property(self, mock_get_model_and_toas):
        """Test model property access."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        assert pulsar.model == mock_model

    @patch("pint.models.get_model_and_toas")
    def test_toas_property(self, mock_get_model_and_toas):
        """Test toas property access."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        assert pulsar.toas == mock_toas

    @patch("pint.models.get_model_and_toas")
    def test_fitter_property(self, mock_get_model_and_toas):
        """Test fitter property access."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_fitter = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        pulsar._fitter = mock_fitter
        assert pulsar.fitter == mock_fitter

    @patch("pint.models.get_model_and_toas")
    @patch("pint.residuals.Residuals")
    def test_residuals_property_with_fitter(self, mock_residuals, mock_get_model_and_toas):
        """Test residuals property when fitter exists."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_fitter = Mock()
        mock_fitter.resids = "fitter_residuals"
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        pulsar._fitter = mock_fitter
        assert pulsar.residuals == "fitter_residuals"

    @patch("pint.models.get_model_and_toas")
    @patch("pint.residuals.Residuals")
    def test_residuals_property_without_fitter(self, mock_residuals, mock_get_model_and_toas):
        """Test residuals property when fitter doesn't exist."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_residuals_instance = Mock()
        mock_residuals.return_value = mock_residuals_instance
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        result = pulsar.residuals

        assert result == mock_residuals_instance
        mock_residuals.assert_called_once_with(mock_toas, mock_model)


class TestPintPulsarLoading:
    """Test PintPulsar loading methods."""

    @patch("pint.models.get_model_and_toas")
    def test_load_from_strings(self, mock_get_model_and_toas):
        """Test loading from string content."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        pulsar.load_from_strings("new PAR", "new TIM")

        mock_get_model_and_toas.assert_called()
        assert pulsar.model == mock_model
        assert pulsar.toas == mock_toas

    @patch("pint.models.get_model_and_toas")
    def test_load_from_files(self, mock_get_model_and_toas):
        """Test loading from files."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        pulsar.load_from_files("new.par", "new.tim")

        mock_get_model_and_toas.assert_called()
        assert pulsar.model == mock_model
        assert pulsar.toas == mock_toas

    @patch("pint.models.get_model_and_toas")
    def test_load_from_file_like(self, mock_get_model_and_toas):
        """Test loading from file-like objects."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        par_file = StringIO("new PAR")
        tim_file = StringIO("new TIM")
        pulsar.load_from_file_like(par_file, tim_file)

        mock_get_model_and_toas.assert_called()
        assert pulsar.model == mock_model
        assert pulsar.toas == mock_toas


class TestPintPulsarFitter:
    """Test PintPulsar fitter creation."""

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter")
    def test_create_fitter_auto(self, mock_fitter_class, mock_get_model_and_toas):
        """Test automatic fitter creation."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_fitter = Mock()
        mock_fitter_class.auto.return_value = mock_fitter
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        result = pulsar.create_fitter("auto", downhill=True)

        assert result == mock_fitter
        mock_fitter_class.auto.assert_called_once_with(mock_toas, mock_model, downhill=True)

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter")
    def test_create_fitter_specific_type(self, mock_fitter_class, mock_get_model_and_toas):
        """Test specific fitter type creation."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_fitter = Mock()
        mock_specific_fitter = Mock()
        mock_specific_fitter.return_value = mock_fitter
        mock_fitter_class.WLSFitter = mock_specific_fitter
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        result = pulsar.create_fitter("WLSFitter")

        assert result == mock_fitter
        mock_specific_fitter.assert_called_once_with(mock_toas, mock_model)

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter")
    def test_create_fitter_unknown_type(self, mock_fitter_class, mock_get_model_and_toas):
        """Test unknown fitter type raises ValueError."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_fitter_class.UnknownFitter = None
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        with pytest.raises(ValueError, match="Unknown fitter type: UnknownFitter"):
            pulsar.create_fitter("UnknownFitter")


class TestPintPulsarTOAProcessing:
    """Test PintPulsar TOA processing pipeline."""

    @patch("pint.models.get_model_and_toas")
    def test_process_toas_with_planets(self, mock_get_model_and_toas):
        """Test TOA processing with planet Shapiro delays."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_model.PLANET_SHAPIRO.value = True
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        # Reset call count since _process_toas was called during initialization
        mock_toas.reset_mock()
        pulsar._process_toas()

        mock_toas.apply_clock_corrections.assert_called_once_with(include_bipm=False)
        mock_toas.compute_TDBs.assert_called_once()
        mock_toas.compute_posvels.assert_called_once_with(planets=True)

    @patch("pint.models.get_model_and_toas")
    def test_process_toas_without_planets(self, mock_get_model_and_toas):
        """Test TOA processing without planet Shapiro delays."""
        mock_model = Mock()
        mock_toas = Mock()
        # Simulate missing PLANET_SHAPIRO attribute
        del mock_model.PLANET_SHAPIRO
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        # Reset call count since _process_toas was called during initialization
        mock_toas.reset_mock()
        pulsar._process_toas()

        mock_toas.apply_clock_corrections.assert_called_once_with(include_bipm=False)
        mock_toas.compute_TDBs.assert_called_once()
        mock_toas.compute_posvels.assert_called_once_with(planets=False)

    @patch("pint.models.get_model_and_toas")
    def test_process_toas_none_toas(self, mock_get_model_and_toas):
        """Test TOA processing when toas is None."""
        mock_model = Mock()
        mock_toas = None
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        pulsar._toas = None
        # Should not raise exception
        pulsar._process_toas()


class TestPintPulsarInfoMethods:
    """Test PintPulsar information retrieval methods."""

    @patch("pint.models.get_model_and_toas")
    def test_get_ephemeris_info(self, mock_get_model_and_toas):
        """Test ephemeris information retrieval."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_toas.ephem = "DE421"
        mock_toas.clock_corr_info = {"bipm_version": "BIPM2017"}
        mock_toas.planets = True
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        info = pulsar.get_ephemeris_info()

        assert info["ephem"] == "DE421"
        assert info["clock_corr_info"] == {"bipm_version": "BIPM2017"}
        assert info["planets"] is True

    @patch("pint.models.get_model_and_toas")
    def test_get_observatory_info(self, mock_get_model_and_toas):
        """Test observatory information retrieval."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_toas.observatories = {"GBT", "AO"}
        mock_toas.table = Mock()
        mock_toas.table.colnames = ["obs", "mjd"]
        mock_toas.table.__getitem__ = Mock(return_value=["GBT", "AO", "GBT"])
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        info = pulsar.get_observatory_info()

        assert "observatories" in info
        assert "toa_counts" in info

    @patch("pint.models.get_model_and_toas")
    def test_get_frequency_info(self, mock_get_model_and_toas):
        """Test frequency information retrieval."""
        import numpy as np

        mock_model = Mock()
        mock_toas = Mock()
        # Use dimensionless values for easier testing
        mock_toas.freqs = np.array([400, 800, 1400])
        mock_toas.is_wideband.return_value = False
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        info = pulsar.get_frequency_info()

        assert "freq_min" in info
        assert "freq_max" in info
        assert "freq_mean" in info
        assert "freq_std" in info
        assert "is_wideband" in info

    @patch("pint.models.get_model_and_toas")
    def test_get_timing_info(self, mock_get_model_and_toas):
        """Test timing information retrieval."""
        import numpy as np

        mock_model = Mock()
        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0, 56002.0])
        mock_toas.ntoas = 3
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        info = pulsar.get_timing_info()

        assert "mjd_min" in info
        assert "mjd_max" in info
        assert "mjd_span" in info
        assert info["ntoas"] == 3

    @patch("pint.models.get_model_and_toas")
    def test_info_methods_with_none_toas(self, mock_get_model_and_toas):
        """Test info methods when toas is None."""
        mock_model = Mock()
        mock_toas = None
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        pulsar._toas = None

        assert pulsar.get_ephemeris_info() == {}
        assert pulsar.get_observatory_info() == {}
        assert pulsar.get_frequency_info() == {}
        assert pulsar.get_timing_info() == {}


class TestPintPulsarOptionalParameters:
    """Test PintPulsar optional parameter handling."""

    @patch("pint.models.get_model_and_toas")
    def test_get_optional_parameter_exists(self, mock_get_model_and_toas):
        """Test getting existing optional parameter."""
        mock_model = Mock()
        mock_toas = Mock()
        mock_model.PLANET_SHAPIRO.value = True
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        result = pulsar._get_optional_parameter("PLANET_SHAPIRO", False)

        assert result is True

    @patch("pint.models.get_model_and_toas")
    def test_get_optional_parameter_missing(self, mock_get_model_and_toas):
        """Test getting missing optional parameter returns default."""
        mock_model = Mock()
        mock_toas = Mock()
        # Simulate missing attribute
        del mock_model.PLANET_SHAPIRO
        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        result = pulsar._get_optional_parameter("PLANET_SHAPIRO", False)

        assert result is False
