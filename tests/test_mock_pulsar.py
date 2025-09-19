"""
Unit tests for MockPulsar class and related mock objects.

Tests the PINT-independent mock implementation for fast testing.
"""

from io import StringIO

import astropy.units as u
import numpy as np
import pytest

from pylk.core.models.mock_pulsar import (
    MockFitter,
    MockParameter,
    MockPulsar,
    MockResiduals,
    MockTimingModel,
    MockTOAs,
)


class TestMockParameter:
    """Test MockParameter class."""

    def test_parameter_creation(self):
        """Test parameter creation with value, units, and description."""
        param = MockParameter(100.0, u.Hz, "Frequency")
        assert param.value == 100.0 * u.Hz  # Should be a Quantity
        assert param.units == u.Hz
        assert param.description == "Frequency"
        assert param.frozen is False
        assert param.quantity == 100.0 * u.Hz

    def test_parameter_string_representation(self):
        """Test parameter string representation."""
        param = MockParameter(100.0, u.Hz, "Frequency")
        assert str(param) == "100.0 Hz"

    def test_parameter_without_description(self):
        """Test parameter creation without description."""
        param = MockParameter(100.0, u.Hz)
        assert param.description == ""


class TestMockTimingModel:
    """Test MockTimingModel class."""

    def test_simple_model_creation(self):
        """Test simple model creation."""
        model = MockTimingModel("simple")
        assert model.complexity == "simple"
        assert "F0" in model.params
        assert "F1" in model.params
        assert "RAJ" in model.params
        assert "DECJ" in model.params
        assert "F2" not in model.params
        assert "DM" not in model.params

    def test_medium_model_creation(self):
        """Test medium complexity model creation."""
        model = MockTimingModel("medium")
        assert model.complexity == "medium"
        assert "F0" in model.params
        assert "F1" in model.params
        assert "F2" in model.params
        assert "DM" in model.params
        assert "PB" not in model.params

    def test_complex_model_creation(self):
        """Test complex model creation."""
        model = MockTimingModel("complex")
        assert model.complexity == "complex"
        assert "F0" in model.params
        assert "F1" in model.params
        assert "F2" in model.params
        assert "DM" in model.params
        assert "PB" in model.params
        assert "A1" in model.params
        assert "ECC" in model.params
        assert "T0" in model.params

    def test_parameter_access(self):
        """Test parameter access via __getattr__."""
        model = MockTimingModel("simple")
        f0 = model.F0
        assert f0.value == 100.0 * u.Hz  # Should be a Quantity
        assert f0.units == u.Hz

    def test_parameter_access_missing(self):
        """Test accessing missing parameter raises AttributeError."""
        model = MockTimingModel("simple")
        with pytest.raises(AttributeError, match="Parameter 'MISSING' not found"):
            _ = model.MISSING

    def test_free_params_property(self):
        """Test free_params property."""
        model = MockTimingModel("simple")
        assert model.free_params == ["F0", "F1", "RAJ", "DECJ"]

    def test_free_params_setter(self):
        """Test free_params setter."""
        model = MockTimingModel("simple")
        model.free_params = ["F0"]
        assert model.free_params == ["F0"]

    def test_params_property(self):
        """Test params property returns all parameters as dictionary."""
        model = MockTimingModel("simple")
        params = model.params
        assert isinstance(params, dict)
        assert "F0" in params
        assert "F1" in params
        # Test that params are MockParameter objects
        assert hasattr(params["F0"], "value")
        assert hasattr(params["F0"], "units")


class TestMockTOAs:
    """Test MockTOAs class."""

    def test_simple_toas_creation(self):
        """Test simple TOAs creation."""
        toas = MockTOAs(n_toas=10, complexity="simple")
        assert toas.n_toas == 10
        assert toas.complexity == "simple"
        assert len(toas.get_mjds()) == 10
        assert len(toas.get_errors()) == 10
        assert len(toas.freqs) == 10
        assert toas.ntoas == 10

    def test_medium_toas_creation(self):
        """Test medium complexity TOAs creation."""
        toas = MockTOAs(n_toas=20, complexity="medium")
        assert toas.n_toas == 20
        assert toas.complexity == "medium"
        assert len(toas.get_mjds()) == 20
        assert len(toas.get_errors()) == 20
        assert len(toas.freqs) == 20

    def test_complex_toas_creation(self):
        """Test complex TOAs creation."""
        toas = MockTOAs(n_toas=30, complexity="complex")
        assert toas.n_toas == 30
        assert toas.complexity == "complex"
        assert len(toas.get_mjds()) == 30
        assert len(toas.get_errors()) == 30
        assert len(toas.freqs) == 30

    def test_mjd_range(self):
        """Test MJD range is reasonable."""
        toas = MockTOAs(n_toas=10, complexity="simple")
        mjds = toas.get_mjds()
        # Compare with proper units
        assert np.all(mjds >= 56000.0 * u.d)
        assert np.all(mjds <= 59000.0 * u.d)
        assert np.all(np.diff(mjds) >= 0 * u.d)  # Sorted

    def test_frequency_generation(self):
        """Test frequency generation based on complexity."""
        # Simple: single frequency
        toas_simple = MockTOAs(n_toas=10, complexity="simple")
        freqs_simple = toas_simple.freqs
        assert np.all(freqs_simple == 1400.0 * u.MHz)

        # Medium: random frequencies
        toas_medium = MockTOAs(n_toas=10, complexity="medium")
        freqs_medium = toas_medium.freqs
        assert np.all(freqs_medium >= 400 * u.MHz)
        assert np.all(freqs_medium <= 2000 * u.MHz)

        # Complex: random frequencies
        toas_complex = MockTOAs(n_toas=10, complexity="complex")
        freqs_complex = toas_complex.freqs
        assert np.all(freqs_complex >= 300 * u.MHz)
        assert np.all(freqs_complex <= 3000 * u.MHz)

    def test_error_generation(self):
        """Test error generation."""
        toas = MockTOAs(n_toas=10, complexity="simple")
        errors = toas.get_errors()
        assert np.all(errors >= 0.1 * u.us)
        assert np.all(errors <= 2.0 * u.us)

    def test_observatory_codes(self):
        """Test observatory code generation."""
        toas = MockTOAs(n_toas=10, complexity="simple")
        obs = toas.observatories
        assert isinstance(obs, set)
        assert len(obs) > 0
        assert all(code in ["@", "GBT", "AO", "VLA"] for code in obs)

    def test_wideband_detection(self):
        """Test wideband detection."""
        toas_simple = MockTOAs(n_toas=10, complexity="simple")
        assert not toas_simple.is_wideband()

        toas_medium = MockTOAs(n_toas=10, complexity="medium")
        assert not toas_medium.is_wideband()

        toas_complex = MockTOAs(n_toas=10, complexity="complex")
        assert toas_complex.is_wideband()

    def test_table_structure(self):
        """Test table structure."""
        toas = MockTOAs(n_toas=5, complexity="simple")
        table = toas.table
        assert "index" in table
        assert "mjd" in table
        assert "freq" in table
        assert "error" in table
        assert "obs" in table
        assert len(table["index"]) == 5

    def test_ephemeris_info(self):
        """Test ephemeris information."""
        toas = MockTOAs(n_toas=10, complexity="simple")
        assert toas.ephem == "DE421"
        assert toas.planets is True
        assert toas.clock_corr_info == {"bipm_version": "BIPM2017"}

    def test_mock_methods(self):
        """Test mock methods don't raise exceptions."""
        toas = MockTOAs(n_toas=10, complexity="simple")
        # Should not raise exceptions
        toas.apply_clock_corrections(include_bipm=False)
        toas.compute_TDBs()
        toas.compute_posvels(planets=True)


class TestMockResiduals:
    """Test MockResiduals class."""

    def test_simple_residuals_creation(self):
        """Test simple residuals creation."""
        model = MockTimingModel("simple")
        toas = MockTOAs(n_toas=10, complexity="simple")
        resids = MockResiduals(toas, model)
        assert len(resids.time_resids) == 10
        assert len(resids.phase_resids) == 10
        assert resids.chi2 > 0
        assert resids.dof > 0
        assert resids.reduced_chi2 > 0

    def test_medium_residuals_creation(self):
        """Test medium complexity residuals creation."""
        model = MockTimingModel("medium")
        toas = MockTOAs(n_toas=20, complexity="medium")
        resids = MockResiduals(toas, model)
        assert len(resids.time_resids) == 20
        assert len(resids.phase_resids) == 20

    def test_complex_residuals_creation(self):
        """Test complex residuals creation."""
        model = MockTimingModel("complex")
        toas = MockTOAs(n_toas=30, complexity="complex")
        resids = MockResiduals(toas, model)
        assert len(resids.time_resids) == 30
        assert len(resids.phase_resids) == 30

    def test_residuals_calculation_methods(self):
        """Test residuals calculation methods."""
        model = MockTimingModel("simple")
        toas = MockTOAs(n_toas=10, complexity="simple")
        resids = MockResiduals(toas, model)

        chi2 = resids.calc_chi2()
        assert chi2 == resids.chi2

        whitened = resids.calc_whitened_resids()
        assert len(whitened) == 10
        assert isinstance(whitened, np.ndarray)

    def test_phase_residuals_calculation(self):
        """Test phase residuals calculation."""
        model = MockTimingModel("simple")
        toas = MockTOAs(n_toas=10, complexity="simple")
        resids = MockResiduals(toas, model)

        # Phase residuals should be time residuals * F0
        # Work with proper units throughout
        expected_phase = resids.time_resids * model.F0.value
        assert np.allclose(resids.phase_resids, expected_phase)


class TestMockFitter:
    """Test MockFitter class."""

    def test_fitter_creation(self):
        """Test fitter creation."""
        model = MockTimingModel("simple")
        toas = MockTOAs(n_toas=10, complexity="simple")
        fitter = MockFitter(toas, model)

        assert fitter.toas == toas
        assert fitter.model == model
        # Run fit to create residuals
        fitter.fit()
        assert isinstance(fitter.residuals, MockResiduals)

    def test_fit_toas(self):
        """Test fit method (renamed from fit_toas)."""
        model = MockTimingModel("simple")
        toas = MockTOAs(n_toas=10, complexity="simple")
        fitter = MockFitter(toas, model)

        # Fit should modify parameters slightly
        result = fitter.fit()

        # Check that fit was successful
        assert result["success"] is True
        assert "Mock fit completed successfully" in result["message"]

        # Parameters should have changed (with some randomness)
        # We can't test exact values due to randomness, but they should be different
        assert fitter.residuals is not None

    def test_fit_method(self):
        """Test fit method (alternative to fit_toas)."""
        model = MockTimingModel("simple")
        toas = MockTOAs(n_toas=10, complexity="simple")
        fitter = MockFitter(toas, model)

        # Should not raise exception
        fitter.fit()


class TestMockPulsar:
    """Test MockPulsar class."""

    def test_simple_pulsar_creation(self):
        """Test simple pulsar creation."""
        pulsar = MockPulsar("", "", complexity="simple", n_toas=20)
        assert pulsar.complexity == "simple"
        assert pulsar.n_toas == 20
        assert isinstance(pulsar.model, MockTimingModel)
        assert isinstance(pulsar.toas, MockTOAs)
        assert isinstance(pulsar.fitter, MockFitter)
        assert isinstance(pulsar.residuals, MockResiduals)

    def test_medium_pulsar_creation(self):
        """Test medium complexity pulsar creation."""
        pulsar = MockPulsar("", "", complexity="medium", n_toas=30)
        assert pulsar.complexity == "medium"
        assert pulsar.n_toas == 30

    def test_complex_pulsar_creation(self):
        """Test complex pulsar creation."""
        pulsar = MockPulsar("", "", complexity="complex", n_toas=40)
        assert pulsar.complexity == "complex"
        assert pulsar.n_toas == 40

    def test_default_parameters(self):
        """Test default parameters."""
        pulsar = MockPulsar("", "")
        assert pulsar.complexity == "simple"
        assert pulsar.n_toas == 50

    def test_properties(self):
        """Test property access."""
        pulsar = MockPulsar("", "", complexity="simple", n_toas=10)
        assert pulsar.model is not None
        assert pulsar.toas is not None
        assert pulsar.fitter is not None
        assert pulsar.residuals is not None

    def test_load_data_strings(self):
        """Test loading from strings."""
        pulsar = MockPulsar("", "", complexity="simple", n_toas=10)
        # Should not raise exception
        pulsar.load_data("PAR content", "TIM content")

    def test_load_data_files(self):
        """Test loading from files."""
        pulsar = MockPulsar("", "", complexity="simple", n_toas=10)
        # Should not raise exception
        pulsar.load_data("test.par", "test.tim")

    def test_load_data_file_like(self):
        """Test loading from file-like objects."""
        pulsar = MockPulsar("", "", complexity="simple", n_toas=10)
        par_file = StringIO("PAR content")
        tim_file = StringIO("TIM content")
        # Should not raise exception
        pulsar.load_data(par_file, tim_file)

    def test_create_fitter(self):
        """Test fitter creation."""
        pulsar = MockPulsar("", "", complexity="simple", n_toas=10)
        fitter = pulsar.create_fitter("auto")
        assert isinstance(fitter, MockFitter)

    def test_get_mock_info(self):
        """Test mock information retrieval."""
        pulsar = MockPulsar("", "", complexity="medium", n_toas=25)
        info = pulsar.get_mock_info()

        assert info["complexity"] == "medium"
        assert info["n_toas"] == 25
        assert "parameters" in info
        assert "free_parameters" in info
        assert "observatories" in info
        assert "is_wideband" in info
        assert "chi2" in info
        assert "reduced_chi2" in info
        assert "dof" in info

    def test_inheritance_from_base_pulsar(self):
        """Test that MockPulsar inherits from BasePulsar."""
        from pylk.core.models.base_pulsar import BasePulsar

        pulsar = MockPulsar("", "")
        assert isinstance(pulsar, BasePulsar)

    def test_base_pulsar_methods(self):
        """Test that MockPulsar implements BasePulsar methods."""
        pulsar = MockPulsar("", "", complexity="simple", n_toas=10)

        # Test parameter access
        f0_value = pulsar.get_parameter_value("F0")
        assert f0_value.value == 100.0 * u.Hz  # Check the value with units

        # Test parameter setting
        pulsar.set_parameter_value("F0", 200.0)
        assert pulsar.get_parameter_value("F0").value == 200.0 * u.Hz

        # Test free parameters
        free_params = pulsar.get_free_parameters()
        assert isinstance(free_params, dict)
        assert "F0" in free_params
        assert "F1" in free_params

        # Test residuals data
        resids_data = pulsar.get_residuals_data()
        assert isinstance(resids_data, dict)
        assert "mjd" in resids_data
        assert "res" in resids_data
        assert "err" in resids_data
        assert "n" in resids_data
        assert "rms_us" in resids_data
        assert "chi2" in resids_data

    def test_fit_method(self):
        """Test fit method from BasePulsar."""
        pulsar = MockPulsar("", "", complexity="simple", n_toas=10)
        result = pulsar.fit(params=["F0"])

        # Check the new format returned by fit method
        assert "success" in result
        assert "statistics" in result
        assert "parameters" in result
        assert result["success"] is True

        # Check statistics
        stats = result["statistics"]
        assert "chi2" in stats
        assert "reduced_chi2" in stats
        assert "dof" in stats


class TestMockPulsarPerformance:
    """Test MockPulsar performance characteristics."""

    def test_fast_creation(self):
        """Test that MockPulsar creates quickly."""
        import time

        start_time = time.time()
        MockPulsar("", "", complexity="simple", n_toas=100)
        creation_time = time.time() - start_time

        # Should be very fast (< 0.1 seconds)
        assert creation_time < 0.1

    def test_fast_fitting(self):
        """Test that MockPulsar fitting is fast."""
        import time

        pulsar = MockPulsar("", "", complexity="medium", n_toas=200)

        start_time = time.time()
        result = pulsar.fit()
        fit_time = time.time() - start_time

        # Should be very fast (< 0.1 seconds)
        assert fit_time < 0.1
        assert "statistics" in result
        assert "chi2" in result["statistics"]

    def test_memory_efficiency(self):
        """Test that MockPulsar is memory efficient."""

        # Create multiple pulsars
        pulsars = []
        for i in range(10):
            pulsar = MockPulsar("", "", complexity="simple", n_toas=50)
            pulsars.append(pulsar)

        # Should not consume excessive memory
        # This is a basic test - in practice, memory usage would be more carefully measured
        assert len(pulsars) == 10
        assert all(isinstance(p, MockPulsar) for p in pulsars)
