"""
Comprehensive units tests for PulsarModel integration.

Tests that all methods returning physical quantities have proper Astropy units.
"""

from unittest.mock import MagicMock, Mock, patch

import astropy.units as u
import numpy as np

from pylk.core.models.pulsar import PulsarModel
from tests.test_units_utils import (
    assert_array_has_units,
    assert_array_is_angle_quantity,
    assert_array_is_frequency_quantity,
    assert_array_is_time_quantity,
    assert_has_units,
    assert_is_angle_quantity,
    assert_is_dimensionless_quantity,
    assert_is_frequency_quantity,
    assert_is_time_quantity,
)


class TestPulsarModelUnits:
    """Test units handling in PulsarModel integration."""

    def test_mock_backend_units(self):
        """Test that MockPulsar backend provides quantities with units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=5)

        # Test model properties
        assert_has_units(model.model.F0.value, "model F0")
        assert_is_frequency_quantity(model.model.F0.value, "model F0")

        assert_has_units(model.model.RAJ.value, "model RAJ")
        assert_is_angle_quantity(model.model.RAJ.value, "model RAJ")

        # Test TOAs properties
        mjds = model.toas.get_mjds()
        errors = model.toas.get_errors()
        freqs = model.toas.freqs

        assert_array_has_units(mjds, "TOA MJDs")
        assert_array_is_time_quantity(mjds, "TOA MJDs")

        assert_array_has_units(errors, "TOA errors")
        assert_array_is_time_quantity(errors, "TOA errors")

        assert_array_has_units(freqs, "TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies")

        # Test residuals properties
        residuals = model.residuals.time_resids
        assert_array_has_units(residuals, "residuals")
        assert_array_is_time_quantity(residuals, "residuals")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_pint_backend_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that PintPulsar backend provides quantities with units."""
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

        # Test PINT backend
        model = PulsarModel(backend="pint")
        model.load(par_path="test.par", tim_path="test.tim")

        # Test model properties
        assert_has_units(model.model.F0.value, "model F0")
        assert_is_frequency_quantity(model.model.F0.value, "model F0")

        assert_has_units(model.model.RAJ.value, "model RAJ")
        assert_is_angle_quantity(model.model.RAJ.value, "model RAJ")

        # Test TOAs properties
        mjds = model.toas.get_mjds()
        errors = model.toas.get_errors()
        freqs = model.toas.freqs

        assert_array_has_units(mjds, "TOA MJDs")
        assert_array_is_time_quantity(mjds, "TOA MJDs")

        assert_array_has_units(errors, "TOA errors")
        assert_array_is_time_quantity(errors, "TOA errors")

        assert_array_has_units(freqs, "TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies")

        # Test residuals properties
        residuals = model.residuals.time_resids
        assert_array_has_units(residuals, "residuals")
        assert_array_is_time_quantity(residuals, "residuals")

    def test_compute_prefit_residuals_units(self):
        """Test that compute_prefit_residuals returns quantities with units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=5)

        # Test residuals computation
        residuals_data = model.compute_prefit_residuals()

        # Verify all data has appropriate units
        assert "mjd" in residuals_data
        assert "res" in residuals_data
        assert "err" in residuals_data
        assert "n" in residuals_data
        assert "rms_us" in residuals_data
        assert "chi2" in residuals_data
        assert "reduced_chi2" in residuals_data
        assert "dof" in residuals_data

        # MJD should have time units (days)
        assert_has_units(residuals_data["mjd"], "MJD data")
        assert_is_time_quantity(residuals_data["mjd"], "MJD data")

        # Residuals should have time units
        assert_has_units(residuals_data["res"], "residuals data")
        assert_is_time_quantity(residuals_data["res"], "residuals data")

        # Errors should have time units
        assert_has_units(residuals_data["err"], "errors data")
        assert_is_time_quantity(residuals_data["err"], "errors data")

        # Statistical measures should be dimensionless (except RMS which has units)
        assert_is_dimensionless_quantity(residuals_data["n"], "n data")
        assert_has_units(residuals_data["rms_us"], "rms_us data")  # RMS should have units
        assert_is_time_quantity(
            residuals_data["rms_us"], "rms_us data"
        )  # RMS should have time units
        assert_is_dimensionless_quantity(residuals_data["chi2"], "chi2 data")
        assert_is_dimensionless_quantity(residuals_data["reduced_chi2"], "reduced_chi2 data")
        assert_is_dimensionless_quantity(residuals_data["dof"], "dof data")

    def test_get_data_units(self):
        """Test that get_data returns quantities with units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=5)

        # Test getting data
        data = model.get_data()

        # Verify get_data returns the correct format
        assert "model" in data
        assert "toas" in data
        assert "residuals" in data
        assert "par_path" in data
        assert "tim_path" in data
        assert "backend_type" in data

        # Verify backend type
        assert data["backend_type"] == "mock"

    def test_selection_methods_units(self):
        """Test that selection methods work with quantities that have units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=5)

        # Get data with units
        residuals_data = model.compute_prefit_residuals()
        mjd = residuals_data["mjd"]
        res = residuals_data["res"]

        # Test area selection with units
        x_min = mjd.value.min()
        x_max = mjd.value.max()
        y_min = res.value.min()
        y_max = res.value.max()

        # Convert to backend units for selection
        x_min_conv = x_min * u.d
        x_max_conv = x_max * u.d
        y_min_conv = y_min * u.us
        y_max_conv = y_max * u.us

        model.select_area(x_min_conv, x_max_conv, y_min_conv, y_max_conv)

        # Verify selection worked
        assert np.sum(model.selected_mask) > 0

        # Test toggle selection
        model.toggle_selection(0)

        # Test single TOA selection
        mask = np.zeros(5, dtype=bool)
        mask[0] = True
        model.set_selection(mask)
        assert model.selected_mask[0]

        # Test area selection with different coordinates
        model.select_area(x_min_conv, x_max_conv, y_min_conv, y_max_conv)

    def test_toa_deletion_units(self):
        """Test that TOA deletion preserves units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=5)

        # Get original data with units
        original_data = model.compute_prefit_residuals()
        original_mjd = original_data["mjd"]
        original_res = original_data["res"]
        original_err = original_data["err"]

        # Verify original data has units
        assert_has_units(original_mjd, "original MJD data")
        assert_is_time_quantity(original_mjd, "original MJD data")

        assert_has_units(original_res, "original residuals data")
        assert_is_time_quantity(original_res, "original residuals data")

        assert_has_units(original_err, "original errors data")
        assert_is_time_quantity(original_err, "original errors data")

        # Delete a TOA
        model.delete_toa(0)

        # Get remaining data
        remaining_data = model.compute_prefit_residuals()
        remaining_mjd = remaining_data["mjd"]
        remaining_res = remaining_data["res"]
        remaining_err = remaining_data["err"]

        # Verify remaining data still has units
        assert_has_units(remaining_mjd, "remaining MJD data")
        assert_is_time_quantity(remaining_mjd, "remaining MJD data")

        assert_has_units(remaining_res, "remaining residuals data")
        assert_is_time_quantity(remaining_res, "remaining residuals data")

        assert_has_units(remaining_err, "remaining errors data")
        assert_is_time_quantity(remaining_err, "remaining errors data")

        # Verify length decreased
        assert len(remaining_mjd) == len(original_mjd) - 1
        assert len(remaining_res) == len(original_res) - 1
        assert len(remaining_err) == len(original_err) - 1

    def test_backend_switching_units(self):
        """Test that backend switching preserves units."""
        # Start with mock backend
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=3)

        # Verify mock backend has units
        mock_data = model.compute_prefit_residuals()
        assert_has_units(mock_data["mjd"], "mock MJD data")
        assert_is_time_quantity(mock_data["mjd"], "mock MJD data")

        # Switch to PINT backend (mocked)
        with (
            patch("pint.models.get_model_and_toas") as mock_get_model,
            patch("pint.fitter.Fitter.auto") as mock_fitter,
            patch("pint.residuals.Residuals") as mock_residuals,
        ):

            # Mock PINT objects
            mock_pint_model = Mock()
            mock_pint_model.F0 = Mock()
            mock_pint_model.F0.value = 100.0 * u.Hz
            mock_pint_model.free_params = ["F0"]
            mock_pint_model.components = []

            mock_pint_toas = Mock()
            mock_pint_toas.get_mjds.return_value = np.array([56000.0, 56001.0, 56002.0]) * u.d
            mock_pint_toas.get_errors.return_value = np.array([1e-6, 2e-6, 3e-6]) * u.s
            mock_pint_toas.freqs = np.array([1400.0, 1500.0, 1600.0]) * u.MHz
            mock_pint_toas.ntoas = 3

            mock_pint_fitter = Mock()
            mock_pint_fitter.resids = Mock()
            mock_pint_fitter.resids.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s

            mock_pint_residuals = Mock()
            mock_pint_residuals.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s

            mock_get_model.return_value = (mock_pint_model, mock_pint_toas)
            mock_fitter.return_value = mock_pint_fitter
            mock_residuals.return_value = mock_pint_residuals

            # Switch to PINT backend by creating new model
            model = PulsarModel(backend="pint")
            model.load(par_path="test.par", tim_path="test.tim")

            # Verify PINT backend has units
            pint_data = model.compute_prefit_residuals()
            assert_has_units(pint_data["mjd"], "PINT MJD data")
            assert_is_time_quantity(pint_data["mjd"], "PINT MJD data")

            assert_has_units(pint_data["res"], "PINT residuals data")
            assert_is_time_quantity(pint_data["res"], "PINT residuals data")

            assert_has_units(pint_data["err"], "PINT errors data")
            assert_is_time_quantity(pint_data["err"], "PINT errors data")

    def test_property_setters_units(self):
        """Test that property setters preserve units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=3)

        # Get original data
        original_mjds = model.toas.get_mjds()

        # Verify original data has units
        assert_array_has_units(original_mjds, "original TOA MJDs")
        assert_array_is_time_quantity(original_mjds, "original TOA MJDs")

        # Test setting properties (should preserve units)
        model.toas = model.toas  # Set to same object
        model.residuals = model.residuals  # Set to same object

        # Verify units are preserved
        mjds_after = model.toas.get_mjds()
        errors_after = model.toas.get_errors()
        freqs_after = model.toas.freqs
        residuals_after = model.residuals.time_resids

        assert_array_has_units(mjds_after, "TOA MJDs after setting")
        assert_array_is_time_quantity(mjds_after, "TOA MJDs after setting")

        assert_array_has_units(errors_after, "TOA errors after setting")
        assert_array_is_time_quantity(errors_after, "TOA errors after setting")

        assert_array_has_units(freqs_after, "TOA frequencies after setting")
        assert_array_is_frequency_quantity(freqs_after, "TOA frequencies after setting")

        assert_array_has_units(residuals_after, "residuals after setting")
        assert_array_is_time_quantity(residuals_after, "residuals after setting")

    def test_hash_methods_units(self):
        """Test that hash methods work with quantities that have units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=3)

        # Test hash methods (should work with units)
        model_hash = model.hash_model_params()
        toas_hash = model.hash_toas()
        residuals_hash = model.hash_residuals()

        # Verify hashes are strings
        assert isinstance(model_hash, str)
        assert isinstance(toas_hash, str)
        assert isinstance(residuals_hash, str)

        # Verify hashes are not empty
        assert len(model_hash) > 0
        assert len(toas_hash) > 0
        assert len(residuals_hash) > 0

    def test_units_consistency_across_operations(self):
        """Test that units are consistent across all operations."""
        model = PulsarModel(backend="mock")
        model.load_mock_data(complexity="simple", n_toas=5)

        # Test multiple operations and verify units consistency
        operations = [
            lambda: model.compute_prefit_residuals(),
            lambda: model.get_data(),
            lambda: model.toas.get_mjds(),
            lambda: model.toas.get_errors(),
            lambda: model.toas.freqs,
            lambda: model.residuals.time_resids,
            lambda: model.model.F0.value,
            lambda: model.model.RAJ.value,
        ]

        for i, operation in enumerate(operations):
            result = operation()

            if isinstance(result, dict):
                # Dictionary result - check values
                for key, value in result.items():
                    if hasattr(value, "unit"):
                        assert_has_units(value, f"operation {i} {key}")
                        if value.unit.is_equivalent(u.s):
                            assert_is_time_quantity(value, f"operation {i} {key}")
                        elif value.unit.is_equivalent(u.Hz):
                            assert_is_frequency_quantity(value, f"operation {i} {key}")
                        elif value.unit.is_equivalent(u.rad):
                            assert_is_angle_quantity(value, f"operation {i} {key}")
            elif hasattr(result, "__len__") and not hasattr(result, "unit") and len(result) > 0:
                # Array-like result
                if hasattr(result[0], "unit"):
                    assert_array_has_units(result, f"operation {i}")
                    if result[0].unit.is_equivalent(u.s):
                        assert_array_is_time_quantity(result, f"operation {i}")
                    elif result[0].unit.is_equivalent(u.Hz):
                        assert_array_is_frequency_quantity(result, f"operation {i}")
                    elif result[0].unit.is_equivalent(u.rad):
                        assert_array_is_angle_quantity(result, f"operation {i}")
            elif hasattr(result, "unit"):
                # Single quantity result
                assert_has_units(result, f"operation {i}")
                if result.unit.is_equivalent(u.s):
                    assert_is_time_quantity(result, f"operation {i}")
                elif result.unit.is_equivalent(u.Hz):
                    assert_is_frequency_quantity(result, f"operation {i}")
                elif result.unit.is_equivalent(u.rad):
                    assert_is_angle_quantity(result, f"operation {i}")

    @patch("pylk.core.models.pulsar.PintPulsar")
    def test_load_pint_units(self, mock_pint_pulsar_class):
        """Test that load() preserves units from PINT objects."""
        # Mock PintPulsar instance
        mock_pint_pulsar = MagicMock()
        mock_pint_pulsar_class.return_value = mock_pint_pulsar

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

        mock_residuals = MagicMock()
        mock_residuals.time_resids = np.array([0.1, -0.2]) * u.us
        mock_residuals.chi2 = 1.5
        mock_residuals.dof = 1
        mock_residuals.reduced_chi2 = 1.5
        mock_residuals.__len__ = lambda: 2

        mock_fitter = MagicMock()
        mock_fitter.resids = mock_residuals

        # Set up the mock PintPulsar properties
        mock_pint_pulsar.model = mock_model
        mock_pint_pulsar.toas = mock_toas
        mock_pint_pulsar.fitter = mock_fitter
        mock_pint_pulsar.residuals = mock_residuals

        # Create model and load PINT data
        model = PulsarModel(backend="pint")
        model.load("test.par", "test.tim")

        # Verify units are preserved
        mjds = model.toas.get_mjds()
        errors = model.toas.get_errors()
        freqs = model.toas.freqs
        residuals = model.residuals.time_resids

        assert_array_has_units(mjds, "TOA MJDs from load")
        assert_array_is_time_quantity(mjds, "TOA MJDs from load")

        assert_array_has_units(errors, "TOA errors from load")
        assert_array_is_time_quantity(errors, "TOA errors from load")

        assert_array_has_units(freqs, "TOA frequencies from load")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies from load")

        assert_array_has_units(residuals, "residuals from load")
        assert_array_is_time_quantity(residuals, "residuals from load")

    @patch("pylk.core.models.pulsar.PintPulsar")
    def test_compute_prefit_residuals_pint_units(self, mock_pint_pulsar_class):
        """Test that compute_prefit_residuals preserves units from PINT objects."""
        # Mock PintPulsar instance
        mock_pint_pulsar = MagicMock()
        mock_pint_pulsar_class.return_value = mock_pint_pulsar

        # Mock residuals data with units
        mock_residuals_data = {
            "mjd": np.array([50000.0, 50001.0]) * u.d,
            "res": np.array([0.1, -0.2]) * u.us,
            "err": np.array([1.0, 1.5]) * u.us,
            "n": 2,
            "rms_us": 0.15,
            "chi2": 1.5,
            "reduced_chi2": 1.5,
            "dof": 1,
        }
        mock_pint_pulsar.get_residuals_data.return_value = mock_residuals_data

        # Create model and load PINT data
        model = PulsarModel(backend="pint")
        model.load("test.par", "test.tim")

        # Compute residuals
        residuals_data = model.compute_prefit_residuals()

        # Verify units are preserved in residuals data
        assert "mjd" in residuals_data
        assert "res" in residuals_data
        assert "err" in residuals_data

        mjd = residuals_data["mjd"]
        res = residuals_data["res"]
        err = residuals_data["err"]

        assert_array_has_units(mjd, "residuals data MJDs")
        assert_array_is_time_quantity(mjd, "residuals data MJDs")

        assert_array_has_units(res, "residuals data residuals")
        assert_array_is_time_quantity(res, "residuals data residuals")

        assert_array_has_units(err, "residuals data errors")
        assert_array_is_time_quantity(err, "residuals data errors")

    @patch("pylk.core.models.pulsar.PintPulsar")
    def test_get_data_pint_units(self, mock_pint_pulsar_class):
        """Test that get_data preserves units from PINT objects."""
        # Mock PintPulsar instance
        mock_pint_pulsar = MagicMock()
        mock_pint_pulsar_class.return_value = mock_pint_pulsar

        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        mock_residuals = MagicMock()
        mock_residuals.time_resids = np.array([0.1, -0.2]) * u.us
        mock_residuals.chi2 = 1.5
        mock_residuals.dof = 1
        mock_residuals.reduced_chi2 = 1.5
        mock_residuals.__len__ = lambda: 2

        mock_fitter = MagicMock()
        mock_fitter.resids = mock_residuals

        # Set up the mock PintPulsar properties
        mock_pint_pulsar.model = mock_model
        mock_pint_pulsar.toas = mock_toas
        mock_pint_pulsar.fitter = mock_fitter
        mock_pint_pulsar.residuals = mock_residuals

        # Create model and load PINT data
        model = PulsarModel(backend="pint")
        model.load("test.par", "test.tim")

        # Get data
        data = model.get_data()

        # Verify units are preserved in data
        assert "backend_type" in data
        assert data["backend_type"] == "pint"

        # Verify the underlying objects still have units
        mjds = model.toas.get_mjds()
        errors = model.toas.get_errors()
        freqs = model.toas.freqs
        residuals = model.residuals.time_resids

        assert_array_has_units(mjds, "data TOA MJDs")
        assert_array_is_time_quantity(mjds, "data TOA MJDs")

        assert_array_has_units(errors, "data TOA errors")
        assert_array_is_time_quantity(errors, "data TOA errors")

        assert_array_has_units(freqs, "data TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "data TOA frequencies")

        assert_array_has_units(residuals, "data residuals")
        assert_array_is_time_quantity(residuals, "data residuals")
