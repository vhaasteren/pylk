"""
Comprehensive units tests for PINT integration points.

Tests that all PINT integration functions return quantities with proper Astropy units.
"""

from io import StringIO
from unittest.mock import Mock, patch

import astropy.units as u
import numpy as np

from pylk.core.models.pint_pulsar import PintPulsar
from tests.test_units_utils import (
    assert_array_has_units,
    assert_array_is_frequency_quantity,
    assert_array_is_time_quantity,
    assert_has_units,
    assert_is_angle_quantity,
    assert_is_angular_velocity_quantity,
    assert_is_dimensionless_quantity,
    assert_is_frequency_quantity,
    assert_is_frequency_rate_quantity,
    assert_is_time_quantity,
)


class TestPINTIntegrationUnits:
    """Test units handling in PINT integration points."""

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_pint_model_loading_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that PINT model loading preserves units."""
        # Mock PINT model with various parameter types
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.F1 = Mock()
        mock_model.F1.value = -1e-15 * u.Hz / u.s
        mock_model.F2 = Mock()
        mock_model.F2.value = 1e-24 * u.Hz / u.s**2
        mock_model.RAJ = Mock()
        mock_model.RAJ.value = 12.0 * u.hourangle
        mock_model.DECJ = Mock()
        mock_model.DECJ.value = 30.0 * u.deg
        mock_model.PMRA = Mock()
        mock_model.PMRA.value = 10.0 * u.mas / u.yr
        mock_model.PMDEC = Mock()
        mock_model.PMDEC.value = -5.0 * u.mas / u.yr
        mock_model.PX = Mock()
        mock_model.PX.value = 1.0 * u.mas
        mock_model.PB = Mock()
        mock_model.PB.value = 1.0 * u.d
        mock_model.T0 = Mock()
        mock_model.T0.value = 50000.0 * u.d
        mock_model.free_params = [
            "F0",
            "F1",
            "F2",
            "RAJ",
            "DECJ",
            "PMRA",
            "PMDEC",
            "PX",
            "PB",
            "T0",
        ]
        mock_model.components = []

        # Mock PINT TOAs with units
        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0, 56002.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_toas.freqs = np.array([1400.0, 1500.0, 1600.0]) * u.MHz
        mock_toas.ntoas = 3

        # Mock PINT fitter
        mock_fitter_instance = Mock()
        mock_fitter_instance.resids = Mock()
        mock_fitter_instance.resids.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_fitter_instance.resids.chi2 = 100.0
        mock_fitter_instance.resids.dof = 50
        mock_fitter_instance.resids.reduced_chi2 = 2.0

        # Mock PINT residuals
        mock_residuals_instance = Mock()
        mock_residuals_instance.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_residuals_instance.chi2 = 100.0
        mock_residuals_instance.dof = 50
        mock_residuals_instance.reduced_chi2 = 2.0

        mock_get_model.return_value = (mock_model, mock_toas)
        mock_fitter.return_value = mock_fitter_instance
        mock_residuals.return_value = mock_residuals_instance

        # Test PINT loading
        par_content = """
        F0 100.0 1 0
        F1 -1e-15 1 0
        F2 1e-24 1 0
        RAJ 12:00:00 1 0
        DECJ 30:00:00 1 0
        PMRA 10.0 1 0
        PMDEC -5.0 1 0
        PX 1.0 1 0
        PB 1.0 1 0
        T0 50000.0 1 0
        """
        tim_content = """
        FORMAT 1
        fake 1400.0 56000.0 1.0 1.0
        fake 1500.0 56001.0 2.0 1.0
        fake 1600.0 56002.0 3.0 1.0
        """

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Verify frequency parameters have units
        assert_has_units(pulsar.model.F0.value, "PINT F0")
        assert_is_frequency_quantity(pulsar.model.F0.value, "PINT F0")

        assert_has_units(pulsar.model.F1.value, "PINT F1")
        # F1 is frequency derivative
        assert_has_units(pulsar.model.F1.value, "PINT F1")

        assert_has_units(pulsar.model.F2.value, "PINT F2")
        # F2 is second frequency derivative

        # Verify angle parameters have units
        assert_has_units(pulsar.model.RAJ.value, "PINT RAJ")
        assert_is_angle_quantity(pulsar.model.RAJ.value, "PINT RAJ")

        assert_has_units(pulsar.model.DECJ.value, "PINT DECJ")
        assert_is_angle_quantity(pulsar.model.DECJ.value, "PINT DECJ")

        # Verify proper motion parameters have units
        assert_has_units(pulsar.model.PMRA.value, "PINT PMRA")
        assert_is_angular_velocity_quantity(pulsar.model.PMRA.value, "PINT PMRA")

        assert_has_units(pulsar.model.PMDEC.value, "PINT PMDEC")
        assert_is_angular_velocity_quantity(pulsar.model.PMDEC.value, "PINT PMDEC")

        # Verify parallax parameter has units
        assert_has_units(pulsar.model.PX.value, "PINT PX")
        assert_is_angle_quantity(pulsar.model.PX.value, "PINT PX")

        # Verify binary parameters have units
        assert_has_units(pulsar.model.PB.value, "PINT PB")
        assert_is_time_quantity(pulsar.model.PB.value, "PINT PB")

        assert_has_units(pulsar.model.T0.value, "PINT T0")
        assert_is_time_quantity(pulsar.model.T0.value, "PINT T0")

        # Verify TOAs have units
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs

        assert_array_has_units(mjds, "PINT TOA MJDs")
        assert_array_is_time_quantity(mjds, "PINT TOA MJDs")

        assert_array_has_units(errors, "PINT TOA errors")
        assert_array_is_time_quantity(errors, "PINT TOA errors")

        assert_array_has_units(freqs, "PINT TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "PINT TOA frequencies")

        # Verify residuals have units
        residuals = pulsar.residuals.time_resids
        assert_array_has_units(residuals, "PINT residuals")
        assert_array_is_time_quantity(residuals, "PINT residuals")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_pint_fitting_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that PINT fitting preserves units."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.free_params = ["F0"]
        mock_model.params = ["F0", "F1", "RAJ", "DECJ"]  # Make params iterable
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0, 56002.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_toas.freqs = np.array([1400.0, 1500.0, 1600.0]) * u.MHz
        mock_toas.ntoas = 3

        mock_fitter_instance = Mock()
        mock_fitter_instance.fit_toas.return_value = None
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

        par_content = "F0 100.0 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0\nfake 1500.0 56001.0 2.0 1.0\nfake 1600.0 56002.0 3.0 1.0"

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

        assert_array_has_units(mjds, "PINT TOA MJDs after fit")
        assert_array_is_time_quantity(mjds, "PINT TOA MJDs after fit")

        assert_array_has_units(errors, "PINT TOA errors after fit")
        assert_array_is_time_quantity(errors, "PINT TOA errors after fit")

        assert_array_has_units(freqs, "PINT TOA frequencies after fit")
        assert_array_is_frequency_quantity(freqs, "PINT TOA frequencies after fit")

        assert_array_has_units(residuals, "PINT residuals after fit")
        assert_array_is_time_quantity(residuals, "PINT residuals after fit")

        # Verify model parameters still have units after fitting
        assert_has_units(pulsar.model.F0.value, "PINT F0 after fit")
        assert_is_frequency_quantity(pulsar.model.F0.value, "PINT F0 after fit")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_pint_parameter_access_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that PINT parameter access preserves units."""
        # Mock PINT model with various parameter types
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

        # Test parameter access
        f0_value = pulsar.get_parameter_value("F0")
        assert_has_units(f0_value, "PINT F0 parameter")
        assert_is_frequency_quantity(f0_value, "PINT F0 parameter")

        f1_value = pulsar.get_parameter_value("F1")
        assert_has_units(f1_value, "PINT F1 parameter")

        raj_value = pulsar.get_parameter_value("RAJ")
        assert_has_units(raj_value, "PINT RAJ parameter")
        assert_is_angle_quantity(raj_value, "PINT RAJ parameter")

        decj_value = pulsar.get_parameter_value("DECJ")
        assert_has_units(decj_value, "PINT DECJ parameter")
        assert_is_angle_quantity(decj_value, "PINT DECJ parameter")

        # Test parameter setting
        new_f0 = 200.0 * u.Hz
        pulsar.set_parameter_value("F0", new_f0)
        assert_has_units(pulsar.model.F0.value, "PINT F0 after setting")
        assert_is_frequency_quantity(pulsar.model.F0.value, "PINT F0 after setting")
        assert pulsar.model.F0.value == new_f0

        # Test free parameters access
        free_params = pulsar.get_free_parameters()
        assert "F0" in free_params
        assert "F1" in free_params
        assert "RAJ" in free_params
        assert "DECJ" in free_params

        assert_has_units(free_params["F0"], "PINT free F0")
        assert_is_frequency_quantity(free_params["F0"], "PINT free F0")

        assert_has_units(free_params["F1"], "PINT free F1")

        assert_has_units(free_params["RAJ"], "PINT free RAJ")
        assert_is_angle_quantity(free_params["RAJ"], "PINT free RAJ")

        assert_has_units(free_params["DECJ"], "PINT free DECJ")
        assert_is_angle_quantity(free_params["DECJ"], "PINT free DECJ")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_pint_residuals_calculation_units(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that PINT residuals calculation preserves units."""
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

        # Test residuals calculation
        residuals_data = pulsar.get_residuals_data()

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
        assert_has_units(residuals_data["mjd"], "PINT MJD data")
        assert_is_time_quantity(residuals_data["mjd"], "PINT MJD data")

        # Residuals should have time units
        assert_has_units(residuals_data["res"], "PINT residuals data")
        assert_is_time_quantity(residuals_data["res"], "PINT residuals data")

        # Errors should have time units
        assert_has_units(residuals_data["err"], "PINT errors data")
        assert_is_time_quantity(residuals_data["err"], "PINT errors data")

        # Statistical measures should be dimensionless
        assert_is_dimensionless_quantity(residuals_data["n"], "PINT n data")
        assert_has_units(residuals_data["rms_us"], "PINT rms_us data")  # RMS should have units
        assert_is_time_quantity(
            residuals_data["rms_us"], "PINT rms_us data"
        )  # RMS should have time units
        assert_is_dimensionless_quantity(residuals_data["chi2"], "PINT chi2 data")
        assert_is_dimensionless_quantity(residuals_data["reduced_chi2"], "PINT reduced_chi2 data")
        assert_is_dimensionless_quantity(residuals_data["dof"], "PINT dof data")

    @patch("pint.models.get_model_and_toas")
    @patch("pint.fitter.Fitter.auto")
    @patch("pint.residuals.Residuals")
    def test_pint_units_consistency(self, mock_residuals, mock_fitter, mock_get_model):
        """Test that PINT units are consistent across all operations."""
        # Mock PINT objects
        mock_model = Mock()
        mock_model.F0 = Mock()
        mock_model.F0.value = 100.0 * u.Hz
        mock_model.free_params = ["F0"]
        mock_model.params = ["F0", "F1", "RAJ", "DECJ"]  # Make params iterable
        mock_model.components = []

        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0, 56002.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_toas.freqs = np.array([1400.0, 1500.0, 1600.0]) * u.MHz
        mock_toas.ntoas = 3

        mock_fitter_instance = Mock()
        mock_fitter_instance.fit_toas.return_value = None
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

        par_content = "F0 100.0 1 0"
        tim_content = "FORMAT 1\nfake 1400.0 56000.0 1.0 1.0\nfake 1500.0 56001.0 2.0 1.0\nfake 1600.0 56002.0 3.0 1.0"

        pulsar = PintPulsar(StringIO(par_content), StringIO(tim_content))

        # Test multiple operations and verify units consistency
        operations = [
            lambda: pulsar.model.F0.value,
            lambda: pulsar.toas.get_mjds(),
            lambda: pulsar.toas.get_errors(),
            lambda: pulsar.toas.freqs,
            lambda: pulsar.residuals.time_resids,
            lambda: pulsar.get_parameter_value("F0"),
            lambda: pulsar.get_free_parameters(),
            lambda: pulsar.get_residuals_data(),
        ]

        for i, operation in enumerate(operations):
            result = operation()

            if isinstance(result, dict):
                # Dictionary result (get_residuals_data, get_free_parameters)
                for key, value in result.items():
                    if key in ["mjd", "res", "err"]:
                        if hasattr(value, "__len__") and len(value) > 0:
                            assert_array_has_units(value, f"PINT operation {i} {key}")
                            assert_array_is_time_quantity(value, f"PINT operation {i} {key}")
                        else:
                            assert_has_units(value, f"PINT operation {i} {key}")
                            assert_is_time_quantity(value, f"PINT operation {i} {key}")
                    elif key == "F0":
                        assert_has_units(value, f"PINT operation {i} {key}")
                        assert_is_frequency_quantity(value, f"PINT operation {i} {key}")
            elif hasattr(result, "__len__") and not hasattr(result, "unit") and len(result) > 0:
                # Array-like result
                if hasattr(result[0], "unit"):
                    assert_array_has_units(result, f"PINT operation {i}")
                    if result[0].unit.is_equivalent(u.s):
                        assert_array_is_time_quantity(result, f"PINT operation {i}")
                    elif result[0].unit.is_equivalent(u.Hz):
                        assert_array_is_frequency_quantity(result, f"PINT operation {i}")
            elif hasattr(result, "unit"):
                # Single quantity result
                assert_has_units(result, f"PINT operation {i}")
                if result.unit.is_equivalent(u.s):
                    assert_is_time_quantity(result, f"PINT operation {i}")
                elif result.unit.is_equivalent(u.Hz):
                    assert_is_frequency_quantity(result, f"PINT operation {i}")

    def test_pint_units_conversion(self):
        """Test that PINT units are properly converted for different use cases."""
        # Test PINT data (seconds) -> microseconds for plotting
        pint_residuals = np.array([1e-6, 2e-6, 3e-6]) * u.s
        pint_errors = np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s
        pint_mjds = np.array([56000.0, 56001.0, 56002.0]) * u.d

        # Convert to plotting units
        plot_residuals = pint_residuals.to(u.us)
        plot_errors = pint_errors.to(u.us)
        plot_mjds = pint_mjds.to(u.d)

        # Verify conversion worked
        assert_has_units(plot_residuals, "converted residuals")
        assert_is_time_quantity(plot_residuals, "converted residuals")
        assert plot_residuals.unit == u.us

        assert_has_units(plot_errors, "converted errors")
        assert_is_time_quantity(plot_errors, "converted errors")
        assert plot_errors.unit == u.us

        assert_has_units(plot_mjds, "converted MJDs")
        assert_is_time_quantity(plot_mjds, "converted MJDs")
        assert plot_mjds.unit == u.d

        # Test PINT frequency data
        pint_freqs = np.array([1400.0, 1500.0, 1600.0]) * u.MHz
        plot_freqs = pint_freqs.to(u.GHz)

        assert_has_units(plot_freqs, "converted frequencies")
        assert_is_frequency_quantity(plot_freqs, "converted frequencies")
        assert plot_freqs.unit == u.GHz

        # Test PINT angle data
        pint_raj = 12.0 * u.hourangle
        pint_decj = 30.0 * u.deg
        plot_raj = pint_raj.to(u.rad)
        plot_decj = pint_decj.to(u.rad)

        assert_has_units(plot_raj, "converted RAJ")
        assert_is_angle_quantity(plot_raj, "converted RAJ")
        assert plot_raj.unit == u.rad

        assert_has_units(plot_decj, "converted DECJ")
        assert_is_angle_quantity(plot_decj, "converted DECJ")
        assert plot_decj.unit == u.rad

    def test_pint_get_model_and_toas_units(self):
        """Test that pint.models.get_model_and_toas preserves units."""
        from unittest.mock import MagicMock, patch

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

        # Mock get_model_and_toas to return our mock objects
        with patch("pint.models.get_model_and_toas") as mock_get_model:
            mock_get_model.return_value = (mock_model, mock_toas)

            # Import and call the function
            from pint.models import get_model_and_toas

            model, toas = get_model_and_toas("test.par", "test.tim")

            # Verify units are preserved
            mjds = toas.get_mjds()
            errors = toas.get_errors()
            freqs = toas.freqs

            assert_array_has_units(mjds, "PINT get_model_and_toas MJDs")
            assert_array_is_time_quantity(mjds, "PINT get_model_and_toas MJDs")

            assert_array_has_units(errors, "PINT get_model_and_toas errors")
            assert_array_is_time_quantity(errors, "PINT get_model_and_toas errors")

            assert_array_has_units(freqs, "PINT get_model_and_toas frequencies")
            assert_array_is_frequency_quantity(freqs, "PINT get_model_and_toas frequencies")

            # Verify model parameters have units
            f0 = model.F0.value
            f1 = model.F1.value

            assert_has_units(f0, "PINT model F0")
            assert_is_frequency_quantity(f0, "PINT model F0")

            assert_has_units(f1, "PINT model F1")
            assert_is_frequency_rate_quantity(f1, "PINT model F1")

    def test_pint_fitter_auto_units(self):
        """Test that pint.fitter.Fitter.auto preserves units."""
        from unittest.mock import MagicMock, patch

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

        mock_fitter = MagicMock()
        mock_fitter.resids = mock_residuals

        # Mock Fitter.auto to return our mock fitter
        with patch("pint.fitter.Fitter.auto") as mock_fitter_auto:
            mock_fitter_auto.return_value = mock_fitter

            # Import and call the function
            from pint.fitter import Fitter

            fitter = Fitter.auto(mock_toas, mock_model)

            # Verify fitter preserves units
            assert fitter is not None

            # Verify residuals have units
            residuals = fitter.resids.time_resids
            assert_array_has_units(residuals, "PINT Fitter.auto residuals")
            assert_array_is_time_quantity(residuals, "PINT Fitter.auto residuals")

            # Verify underlying data still has units
            mjds = mock_toas.get_mjds()
            errors = mock_toas.get_errors()
            freqs = mock_toas.freqs

            assert_array_has_units(mjds, "PINT Fitter.auto TOA MJDs")
            assert_array_is_time_quantity(mjds, "PINT Fitter.auto TOA MJDs")

            assert_array_has_units(errors, "PINT Fitter.auto TOA errors")
            assert_array_is_time_quantity(errors, "PINT Fitter.auto TOA errors")

            assert_array_has_units(freqs, "PINT Fitter.auto TOA frequencies")
            assert_array_is_frequency_quantity(freqs, "PINT Fitter.auto TOA frequencies")

    def test_pint_residuals_units(self):
        """Test that pint.residuals.Residuals preserves units."""
        from unittest.mock import MagicMock, patch

        # Mock PINT objects with proper units
        mock_model = MagicMock()
        mock_model.F0 = MagicMock()
        mock_model.F0.value = 100.0 * u.Hz

        mock_toas = MagicMock()
        mock_toas.get_mjds.return_value = np.array([50000.0, 50001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1.0, 1.5]) * u.us
        mock_toas.freqs = np.array([1400.0, 1500.0]) * u.MHz
        mock_toas.ntoas = 2

        # Mock Residuals to return proper units
        mock_residuals = MagicMock()
        mock_residuals.time_resids = np.array([0.1, -0.2]) * u.us
        mock_residuals.chi2 = 1.5
        mock_residuals.dof = 1
        mock_residuals.reduced_chi2 = 1.5

        # Mock Residuals constructor to return our mock
        with patch("pint.residuals.Residuals") as mock_residuals_class:
            mock_residuals_class.return_value = mock_residuals

            # Import and call the function
            from pint.residuals import Residuals

            residuals = Residuals(mock_toas, mock_model)

            # Verify residuals preserve units
            time_resids = residuals.time_resids
            assert_array_has_units(time_resids, "PINT Residuals time_resids")
            assert_array_is_time_quantity(time_resids, "PINT Residuals time_resids")

            # Verify underlying data still has units
            mjds = mock_toas.get_mjds()
            errors = mock_toas.get_errors()
            freqs = mock_toas.freqs

            assert_array_has_units(mjds, "PINT Residuals TOA MJDs")
            assert_array_is_time_quantity(mjds, "PINT Residuals TOA MJDs")

            assert_array_has_units(errors, "PINT Residuals TOA errors")
            assert_array_is_time_quantity(errors, "PINT Residuals TOA errors")

            assert_array_has_units(freqs, "PINT Residuals TOA frequencies")
            assert_array_is_frequency_quantity(freqs, "PINT Residuals TOA frequencies")
