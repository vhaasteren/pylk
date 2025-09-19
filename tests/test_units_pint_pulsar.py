"""
Comprehensive units tests for PintPulsar class.

Tests that all methods returning physical quantities have proper Astropy units.
"""

from io import StringIO
from unittest.mock import MagicMock, Mock, patch

import astropy.units as u
import numpy as np

from pylk.core.models.pint_pulsar import PintPulsar
from tests.test_units_utils import (
    assert_array_has_units,
    assert_array_is_frequency_quantity,
    assert_array_is_time_quantity,
    assert_has_units,
    assert_is_angle_quantity,
    assert_is_dimensionless_quantity,
    assert_is_frequency_quantity,
    assert_is_time_quantity,
)


class TestPintPulsarUnits:
    """Test units handling in PintPulsar class."""

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_initialization_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that PintPulsar initialization preserves units."""
        # Mock PINT objects with units
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.F1 = Mock()
        mock_model.F1.value = -1e-15 * u.Hz / u.s
        mock_model.RAJ = Mock()
        mock_model.RAJ.value = 12.0 * u.hourangle
        mock_model.DECJ = Mock()
        mock_model.DECJ.value = 30.0 * u.deg
        mock_model.free_params = ["F0", "F1", "RAJ", "DECJ"]
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0, 56002.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_toas.freqs = np.array([1400.0, 1500.0, 1600.0]) * u.MHz
        mock_toas.ntoas = 3

        mock_fitter_instance = Mock()
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_fitter_instance.resids.chi2 = 100.0
        mock_fitter_instance.resids.dof = 50
        mock_fitter_instance.resids.reduced_chi2 = 2.0

        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_residuals_instance.chi2 = 100.0
        mock_residuals_instance.dof = 50
        mock_residuals_instance.reduced_chi2 = 2.0

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        # Test initialization
        par_content = "F0 100.0 1 0\nF1 -1e-15 1 0\nRAJ 12:00:00 1 0\nDECJ 30:00:00 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0\nfake 1500.0 56001.0 2.0 1.0\nfake 1600.0 56002.0 3.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Verify model parameters have units
        assert_has_units(pulsar.model.F0.value, "model F0")
        assert_is_frequency_quantity(pulsar.model.F0.value, "model F0")

        assert_has_units(pulsar.model.F1.value, "model F1")

        assert_has_units(pulsar.model.RAJ.value, "model RAJ")
        assert_is_angle_quantity(pulsar.model.RAJ.value, "model RAJ")

        assert_has_units(pulsar.model.DECJ.value, "model DECJ")
        assert_is_angle_quantity(pulsar.model.DECJ.value, "model DECJ")

        # Verify TOAs have units
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs

        assert_array_has_units(mjds, "TOA MJDs")
        assert_array_is_time_quantity(mjds, "TOA MJDs")

        assert_array_has_units(errors, "TOA errors")
        assert_array_is_time_quantity(errors, "TOA errors")

        assert_array_has_units(freqs, "TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies")

        # Verify residuals have units
        residuals = pulsar.residuals.time_resids
        assert_array_has_units(residuals, "residuals")
        assert_array_is_time_quantity(residuals, "residuals")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_properties_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that PintPulsar properties return objects with units."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.free_params = ["F0"]
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6, 2e-6]) * u.s
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_fitter_instance = Mock()
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6, 2e-6]) * u.s

        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6, 2e-6]) * u.s

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        par_content = "F0 100.0 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0\nfake 1500.0 56001.0 2.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Set the fitter directly for testing
        pulsar._fitter = mock_fitter_instance
        mock_fitter_instance.resids = mock_residuals_instance

        # Test model property
        model = pulsar.model
        assert model is mock_model
        assert_has_units(model.F0.value, "model F0")
        assert_is_frequency_quantity(model.F0.value, "model F0")

        # Test toas property
        toas = pulsar.toas
        assert toas is mock_toas

        mjds = toas.get_mjds()
        errors = toas.get_errors()
        freqs = toas.freqs

        assert_array_has_units(mjds, "TOA MJDs")
        assert_array_is_time_quantity(mjds, "TOA MJDs")

        assert_array_has_units(errors, "TOA errors")
        assert_array_is_time_quantity(errors, "TOA errors")

        assert_array_has_units(freqs, "TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies")

        # Test residuals property
        residuals = pulsar.residuals
        assert residuals is mock_residuals_instance

        time_resids = residuals.time_resids
        assert_array_has_units(time_resids, "residuals")
        assert_array_is_time_quantity(time_resids, "residuals")

        # Test fitter property
        fitter = pulsar.fitter
        assert fitter is mock_fitter_instance

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_get_parameter_value_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that get_parameter_value returns quantities with units."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.F1 = Mock()
        mock_model.F1.value = -1e-15 * u.Hz / u.s
        mock_model.RAJ = Mock()
        mock_model.RAJ.value = 12.0 * u.hourangle
        mock_model.free_params = ["F0", "F1", "RAJ"]
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6]) * u.s
        mock_toas.freqs = np.array([1400.0]) * u.MHz
        mock_toas.ntoas = 1

        mock_fitter_instance = Mock()
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6]) * u.s

        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6]) * u.s

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        par_content = "F0 100.0 1 0\nF1 -1e-15 1 0\nRAJ 12:00:00 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Test frequency parameter
        f0_value = pulsar.get_parameter_value("F0")
        assert_has_units(f0_value, "F0 parameter")
        assert_is_frequency_quantity(f0_value, "F0 parameter")

        # Test frequency derivative parameter
        f1_value = pulsar.get_parameter_value("F1")
        assert_has_units(f1_value, "F1 parameter")

        # Test angle parameter
        raj_value = pulsar.get_parameter_value("RAJ")
        assert_has_units(raj_value, "RAJ parameter")
        assert_is_angle_quantity(raj_value, "RAJ parameter")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_set_parameter_value_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that set_parameter_value accepts quantities with units."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.free_params = ["F0"]
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6]) * u.s
        mock_toas.freqs = np.array([1400.0]) * u.MHz
        mock_toas.ntoas = 1

        mock_fitter_instance = Mock()
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6]) * u.s

        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6]) * u.s

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        par_content = "F0 100.0 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Test setting frequency parameter with units
        new_f0 = 200.0 * u.Hz
        pulsar.set_parameter_value("F0", new_f0)

        # Verify parameter was set with units
        assert_has_units(mock_model.F0.value, "F0 after setting")
        assert_is_frequency_quantity(mock_model.F0.value, "F0 after setting")
        assert mock_model.F0.value == new_f0

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_get_free_parameters_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that get_free_parameters returns quantities with units."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.F1 = Mock()
        mock_model.F1.value = -1e-15 * u.Hz / u.s
        mock_model.RAJ = Mock()
        mock_model.RAJ.value = 12.0 * u.hourangle
        mock_model.DECJ = Mock()
        mock_model.DECJ.value = 30.0 * u.deg
        mock_model.free_params = ["F0", "F1", "RAJ", "DECJ"]
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6]) * u.s
        mock_toas.freqs = np.array([1400.0]) * u.MHz
        mock_toas.ntoas = 1

        mock_fitter_instance = Mock()
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6]) * u.s

        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6]) * u.s

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        par_content = "F0 100.0 1 0\nF1 -1e-15 1 0\nRAJ 12:00:00 1 0\nDECJ 30:00:00 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Test getting free parameters
        params = pulsar.get_free_parameters()

        # Verify all parameters have units
        assert "F0" in params
        assert "F1" in params
        assert "RAJ" in params
        assert "DECJ" in params

        assert_has_units(params["F0"], "F0 free parameter")
        assert_is_frequency_quantity(params["F0"], "F0 free parameter")

        assert_has_units(params["F1"], "F1 free parameter")

        assert_has_units(params["RAJ"], "RAJ free parameter")
        assert_is_angle_quantity(params["RAJ"], "RAJ free parameter")

        assert_has_units(params["DECJ"], "DECJ free parameter")
        assert_is_angle_quantity(params["DECJ"], "DECJ free parameter")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_set_free_parameters_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that set_free_parameters accepts quantities with units."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.F1 = Mock()
        mock_model.F1.value = -1e-15 * u.Hz / u.s
        mock_model.RAJ = Mock()
        mock_model.RAJ.value = 12.0 * u.hourangle
        mock_model.DECJ = Mock()
        mock_model.DECJ.value = 30.0 * u.deg
        mock_model.free_params = ["F0", "F1", "RAJ", "DECJ"]
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6]) * u.s
        mock_toas.freqs = np.array([1400.0]) * u.MHz
        mock_toas.ntoas = 1

        mock_fitter_instance = Mock()
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6]) * u.s

        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6]) * u.s

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        par_content = "F0 100.0 1 0\nF1 -1e-15 1 0\nRAJ 12:00:00 1 0\nDECJ 30:00:00 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Test setting free parameters with units
        new_params = {
            "F0": 200.0 * u.Hz,
            "F1": -2e-15 * u.Hz / u.s,
            "RAJ": 13.0 * u.hourangle,
            "DECJ": 31.0 * u.deg,
        }

        pulsar.set_free_parameters(new_params)

        # Verify all parameters were set with units
        assert_has_units(mock_model.F0.value, "F0 after setting")
        assert_is_frequency_quantity(mock_model.F0.value, "F0 after setting")

        assert_has_units(mock_model.F1.value, "F1 after setting")

        assert_has_units(mock_model.RAJ.value, "RAJ after setting")
        assert_is_angle_quantity(mock_model.RAJ.value, "RAJ after setting")

        assert_has_units(mock_model.DECJ.value, "DECJ after setting")
        assert_is_angle_quantity(mock_model.DECJ.value, "DECJ after setting")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_get_residuals_data_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that get_residuals_data returns quantities with units."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.free_params = ["F0", "F1"]
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0, 56002.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_toas.ntoas = 3

        mock_fitter_instance = Mock()
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_fitter_instance.resids.chi2 = 100.0
        mock_fitter_instance.resids.dof = 50
        mock_fitter_instance.resids.reduced_chi2 = 2.0

        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_residuals_instance.chi2 = 100.0
        mock_residuals_instance.dof = 50
        mock_residuals_instance.reduced_chi2 = 2.0

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        par_content = "F0 100.0 1 0\nF1 -1e-15 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0\nfake 1500.0 56001.0 2.0 1.0\nfake 1600.0 56002.0 3.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Test getting residuals data
        data = pulsar.get_residuals_data()

        # Verify all data has appropriate units
        assert "mjd" in data
        assert "res" in data
        assert "err" in data
        assert "n" in data
        assert "rms_us" in data
        assert "chi2" in data
        assert "reduced_chi2" in data
        assert "dof" in data

        # MJD should have time units (days)
        assert_has_units(data["mjd"], "MJD data")
        assert_is_time_quantity(data["mjd"], "MJD data")

        # Residuals should have time units
        assert_has_units(data["res"], "residuals data")
        assert_is_time_quantity(data["res"], "residuals data")

        # Errors should have time units
        assert_has_units(data["err"], "errors data")
        assert_is_time_quantity(data["err"], "errors data")

        # Statistical measures should be dimensionless
        assert_is_dimensionless_quantity(data["n"], "n data")
        assert_has_units(data["rms_us"], "rms_us data")  # RMS should have units
        assert_is_time_quantity(data["rms_us"], "rms_us data")  # RMS should have time units
        assert_is_dimensionless_quantity(data["chi2"], "chi2 data")
        assert_is_dimensionless_quantity(data["reduced_chi2"], "reduced_chi2 data")
        assert_is_dimensionless_quantity(data["dof"], "dof data")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_fit_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that fit method preserves units."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.free_params = ["F0"]
        mock_model.params = ["F0", "F1", "RAJ", "DECJ"]  # Make params iterable
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6]) * u.s
        mock_toas.freqs = np.array([1400.0]) * u.MHz
        mock_toas.ntoas = 1

        mock_fitter_instance = Mock()
        mock_fitter_instance.fit_toas.return_value = None
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6]) * u.s

        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6]) * u.s

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        par_content = "F0 100.0 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Test fitting
        pulsar.fit()

        # Verify fitter was called
        mock_fitter_instance.fit_toas.assert_called_once()

        # Verify units are preserved after fitting
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs
        residuals = pulsar.residuals.time_resids

        assert_array_has_units(mjds, "TOA MJDs after fit")
        assert_array_is_time_quantity(mjds, "TOA MJDs after fit")

        assert_array_has_units(errors, "TOA errors after fit")
        assert_array_is_time_quantity(errors, "TOA errors after fit")

        assert_array_has_units(freqs, "TOA frequencies after fit")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies after fit")

        assert_array_has_units(residuals, "residuals after fit")
        assert_array_is_time_quantity(residuals, "residuals after fit")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_load_from_strings_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that load_from_strings preserves units from PINT objects."""
        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.F1 = MagicMock()
        mock_model.F1.value = -1e-15 * u.Hz / u.s

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_get_model.return_value = (mock_model, mock_toas)

        # Create pulsar and load from strings
        pulsar = PintPulsar(StringIO("F0 100.0"), StringIO("test"))

        # Verify units are preserved
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs

        assert_array_has_units(mjds, "TOA MJDs from strings")
        assert_array_is_time_quantity(mjds, "TOA MJDs from strings")

        assert_array_has_units(errors, "TOA errors from strings")
        assert_array_is_time_quantity(errors, "TOA errors from strings")

        assert_array_has_units(freqs, "TOA frequencies from strings")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies from strings")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_load_from_files_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that load_from_files preserves units from PINT objects."""
        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_get_model.return_value = (mock_model, mock_toas)

        # Create pulsar and load from files
        pulsar = PintPulsar("test.par", "test.tim")

        # Verify units are preserved
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs

        assert_array_has_units(mjds, "TOA MJDs from files")
        assert_array_is_time_quantity(mjds, "TOA MJDs from files")

        assert_array_has_units(errors, "TOA errors from files")
        assert_array_is_time_quantity(errors, "TOA errors from files")

        assert_array_has_units(freqs, "TOA frequencies from files")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies from files")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_load_from_file_like_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that load_from_file_like preserves units from PINT objects."""
        from io import StringIO

        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_get_model.return_value = (mock_model, mock_toas)

        # Create pulsar and load from file-like objects
        par_file = StringIO("F0 100.0")
        tim_file = StringIO("test")
        pulsar = PintPulsar(par_file, tim_file)

        # Verify units are preserved
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs

        assert_array_has_units(mjds, "TOA MJDs from file-like")
        assert_array_is_time_quantity(mjds, "TOA MJDs from file-like")

        assert_array_has_units(errors, "TOA errors from file-like")
        assert_array_is_time_quantity(errors, "TOA errors from file-like")

        assert_array_has_units(freqs, "TOA frequencies from file-like")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies from file-like")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_create_fitter_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that create_fitter preserves units from PINT objects."""
        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter

        # Create pulsar and fitter
        pulsar = PintPulsar(StringIO("F0 100.0"), StringIO("test"))
        fitter = pulsar.create_fitter()

        # Verify fitter preserves units
        assert fitter is not None

        # Verify units are still accessible through pulsar
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs

        assert_array_has_units(mjds, "TOA MJDs after fitter creation")
        assert_array_is_time_quantity(mjds, "TOA MJDs after fitter creation")

        assert_array_has_units(errors, "TOA errors after fitter creation")
        assert_array_is_time_quantity(errors, "TOA errors after fitter creation")

        assert_array_has_units(freqs, "TOA frequencies after fitter creation")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies after fitter creation")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_process_toas_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that _process_toas preserves units from PINT objects."""
        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.PLANET_SHAPIRO = MagicMock()
        mock_model.PLANET_SHAPIRO.value = False

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_get_model.return_value = (mock_model, mock_toas)

        # Create pulsar (which calls _process_toas)
        pulsar = PintPulsar(StringIO("F0 100.0"), StringIO("test"))

        # Verify units are preserved after processing
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs

        assert_array_has_units(mjds, "TOA MJDs after processing")
        assert_array_is_time_quantity(mjds, "TOA MJDs after processing")

        assert_array_has_units(errors, "TOA errors after processing")
        assert_array_is_time_quantity(errors, "TOA errors after processing")

        assert_array_has_units(freqs, "TOA frequencies after processing")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies after processing")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_get_ephemeris_info_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that get_ephemeris_info preserves units from PINT objects."""
        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2
        mock_toas.ephem = "DE421"
        mock_toas.clock_corr_info = {"info": "test"}
        mock_toas.planets = ["Earth", "Jupiter"]

        mock_get_model.return_value = (mock_model, mock_toas)

        # Create pulsar and get ephemeris info
        pulsar = PintPulsar(StringIO("F0 100.0"), StringIO("test"))
        info = pulsar.get_ephemeris_info()

        # Verify info is returned (units are not relevant for this info)
        assert isinstance(info, dict)
        assert "ephem" in info
        assert "clock_corr_info" in info
        assert "planets" in info

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_get_observatory_info_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that get_observatory_info preserves units from PINT objects."""

        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2
        mock_toas.observatories = ["GBT", "Arecibo"]

        # Mock table with observatory data
        mock_table = MagicMock()
        mock_table.colnames = ["obs"]
        mock_table.__getitem__.return_value = ["GBT", "Arecibo"]
        mock_toas.table = mock_table

        mock_get_model.return_value = (mock_model, mock_toas)

        # Create pulsar and get observatory info
        pulsar = PintPulsar(StringIO("F0 100.0"), StringIO("test"))
        info = pulsar.get_observatory_info()

        # Verify info is returned (units are not relevant for this info)
        assert isinstance(info, dict)
        assert "observatories" in info
        assert "toa_counts" in info

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_get_frequency_info_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that get_frequency_info preserves units from PINT objects."""
        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2
        mock_toas.is_wideband.return_value = False

        mock_get_model.return_value = (mock_model, mock_toas)

        # Create pulsar and get frequency info
        pulsar = PintPulsar(StringIO("F0 100.0"), StringIO("test"))
        info = pulsar.get_frequency_info()

        # Verify info is returned (units are not relevant for this info)
        assert isinstance(info, dict)
        assert "freq_min" in info
        assert "freq_max" in info
        assert "freq_mean" in info
        assert "freq_std" in info
        assert "is_wideband" in info

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_get_timing_info_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that get_timing_info preserves units from PINT objects."""
        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_get_model.return_value = (mock_model, mock_toas)

        # Create pulsar and get timing info
        pulsar = PintPulsar(StringIO("F0 100.0"), StringIO("test"))
        info = pulsar.get_timing_info()

        # Verify info is returned (units are not relevant for this info)
        assert isinstance(info, dict)
        assert "mjd_min" in info
        assert "mjd_max" in info
        assert "mjd_span" in info
        assert "ntoas" in info
