"""
Tests for Vela.jl parameter transformation system.

This module tests the proper handling of Vela.jl's two-stage parameter system:
1. Unit cube [0,1] space for optimization
2. Transformed space for Vela.jl likelihood calculations
"""

from pathlib import Path

import astropy.units as u
import pytest

from pylk.core.models.exceptions import PulsarParameterError
from pylk.core.models.vela_pulsar import VelaPulsar


class TestVelaParameterTransformation:
    """Test Vela.jl parameter transformation system."""

    @pytest.fixture
    def vela_pulsar(self):
        """Create a VelaPulsar instance for testing."""
        par_file = Path("data/NGC6440E.solved.par")
        tim_file = Path("data/NGC6440E.solved.tim")

        if not par_file.exists() or not tim_file.exists():
            pytest.skip("Test data files not available")

        return VelaPulsar(par_file, tim_file)

    def test_parameter_loading(self, vela_pulsar):
        """Test that parameters are loaded correctly."""
        # Check that F0 parameter is positive
        f0 = vela_pulsar.get_parameter_value("F0")
        assert f0.value > 0, "F0 parameter should be positive"
        assert f0.unit == u.Hz, "F0 parameter should have Hz units"

        # Check that F1 parameter exists
        f1 = vela_pulsar.get_parameter_value("F1")
        assert f1.unit == u.Hz / u.s, "F1 parameter should have Hz/s units"

    def test_parameter_scaling(self, vela_pulsar):
        """Test that parameter scaling is applied correctly."""
        # Get parameter values
        f0 = vela_pulsar.get_parameter_value("F0")

        # Check that the value is reasonable (not negative or extremely small)
        assert f0.value > 10, "F0 should be greater than 10 Hz"
        assert f0.value < 1000, "F0 should be less than 1000 Hz"

        # Check that units are preserved
        assert hasattr(f0, "unit"), "Parameter should have units"
        assert f0.unit == u.Hz, "F0 should have Hz units"

    def test_parameter_setting(self, vela_pulsar):
        """Test that parameters can be set correctly."""
        # Get original F0 value
        original_f0 = vela_pulsar.get_parameter_value("F0")

        # Set a new F0 value
        new_f0_value = 100.0 * u.Hz
        vela_pulsar.set_parameter_value("F0", new_f0_value)

        # Check that the value was set correctly
        updated_f0 = vela_pulsar.get_parameter_value("F0")
        assert abs(updated_f0.value - 100.0) < 1e-10, "F0 should be set to 100.0 Hz"
        assert updated_f0.unit == u.Hz, "F0 should still have Hz units"

        # Restore original value
        vela_pulsar.set_parameter_value("F0", original_f0)

    def test_unit_cube_transformation(self, vela_pulsar):
        """Test unit cube parameter transformation."""
        # Test that we can find unit cube values for current parameters
        unit_cube_values = vela_pulsar._get_unit_cube_from_params(vela_pulsar._spnta.maxpost_params)

        # Check that all values are in [0,1] range
        assert all(0 <= val <= 1 for val in unit_cube_values), "Unit cube values should be in [0,1]"
        assert (
            len(unit_cube_values) == vela_pulsar._spnta.ndim
        ), "Should have correct number of parameters"

        # Test that transformation works
        transformed = vela_pulsar._spnta.prior_transform(unit_cube_values)
        assert len(transformed) == len(unit_cube_values), "Transformed should have same length"

    def test_fitting_initialization(self, vela_pulsar):
        """Test that fitting can be initialized correctly."""
        # Create a fitter
        fitter = vela_pulsar.create_fitter("vela_wls")

        # Check that fitter was created
        assert fitter is not None, "Fitter should be created"
        assert hasattr(fitter, "fit"), "Fitter should have fit method"

        # Check that initial values are in unit cube space
        initial_values = fitter.x0
        assert all(
            0 <= val <= 1 for val in initial_values
        ), "Initial values should be in unit cube [0,1]"

    def test_fitting_execution(self, vela_pulsar):
        """Test that fitting can be executed successfully."""
        # Create a fitter
        fitter = vela_pulsar.create_fitter("vela_wls")

        # Run the fit
        result = fitter.fit()

        # Check that fit completed successfully
        assert result["success"], "Fit should complete successfully"
        assert "statistics" in result, "Result should contain statistics"
        assert "parameters" in result, "Result should contain parameters"

    def test_units_preservation(self, vela_pulsar):
        """Test that units are preserved throughout all operations."""
        # Test parameter access
        f0 = vela_pulsar.get_parameter_value("F0")
        assert hasattr(f0, "unit"), "Parameter should have units"
        assert f0.unit == u.Hz, "F0 should have Hz units"

        # Test parameter setting with units
        new_f0 = 200.0 * u.Hz
        vela_pulsar.set_parameter_value("F0", new_f0)

        # Check that units are preserved
        updated_f0 = vela_pulsar.get_parameter_value("F0")
        assert updated_f0.unit == u.Hz, "Units should be preserved after setting"
        assert abs(updated_f0.value - 200.0) < 1e-10, "Value should be set correctly"

    def test_error_handling(self, vela_pulsar):
        """Test error handling for invalid operations."""
        # Test invalid parameter name
        with pytest.raises(PulsarParameterError):
            vela_pulsar.get_parameter_value("INVALID_PARAM")

        # Test invalid parameter value
        with pytest.raises(PulsarParameterError):
            vela_pulsar.set_parameter_value("F0", "invalid_value")

    def test_parameter_conversion_fix(self, vela_pulsar):
        """Test that parameter conversion issues are fixed."""
        # Check that F0 parameter is positive after loading
        f0 = vela_pulsar.get_parameter_value("F0")
        assert f0.value > 0, "F0 should be positive after parameter conversion fix"

        # Check that the value is reasonable
        assert 10 < f0.value < 1000, "F0 should be in reasonable range"

    def test_model_wrapper_properties(self, vela_pulsar):
        """Test that model wrapper properties work correctly."""
        model = vela_pulsar.model

        # Test parameter access through model wrapper
        f0_param = model["F0"]
        assert hasattr(f0_param, "quantity"), "Parameter should have quantity property"
        assert hasattr(f0_param, "units"), "Parameter should have units property"
        assert hasattr(f0_param, "uncertainty"), "Parameter should have uncertainty property"

        # Test parameter setting through model wrapper
        original_quantity = f0_param.quantity
        new_quantity = 150.0 * u.Hz
        f0_param.quantity = new_quantity

        # Check that the parameter was updated
        updated_quantity = f0_param.quantity
        assert abs(updated_quantity.value - 150.0) < 1e-10, "Parameter should be updated"
        assert updated_quantity.unit == u.Hz, "Units should be preserved"

        # Restore original value
        f0_param.quantity = original_quantity

    def test_parameter_validation(self, vela_pulsar):
        """Test parameter validation."""
        # Test valid parameter
        vela_pulsar._validate_parameter_exists("F0")

        # Test invalid parameter
        with pytest.raises(PulsarParameterError):
            vela_pulsar._validate_parameter_exists("INVALID")

        # Test valid parameter value
        vela_pulsar._validate_parameter_value("F0", 100.0 * u.Hz)

        # Test invalid parameter value
        with pytest.raises(PulsarParameterError):
            vela_pulsar._validate_parameter_value("F0", "invalid")

    def test_batch_parameter_validation(self, vela_pulsar):
        """Test batch parameter validation."""
        # Test valid batch
        valid_params = {"F0": 100.0 * u.Hz, "F1": 1e-15 * u.Hz / u.s}
        vela_pulsar._validate_parameter_batch(valid_params)

        # Test invalid batch
        invalid_params = {"F0": 100.0 * u.Hz, "INVALID": 1.0}
        with pytest.raises(PulsarParameterError):
            vela_pulsar._validate_parameter_batch(invalid_params)


class TestVelaParameterTransformationIntegration:
    """Integration tests for Vela.jl parameter transformation."""

    def test_full_fitting_workflow(self):
        """Test the complete fitting workflow."""
        par_file = Path("data/NGC6440E.solved.par")
        tim_file = Path("data/NGC6440E.solved.tim")

        if not par_file.exists() or not tim_file.exists():
            pytest.skip("Test data files not available")

        # Create pulsar
        pulsar = VelaPulsar(par_file, tim_file)

        # Test parameter access
        f0 = pulsar.get_parameter_value("F0")
        assert f0.value > 0, "F0 should be positive"

        # Test fitting
        fitter = pulsar.create_fitter("vela_wls")
        result = fitter.fit()

        # Check results
        assert result["success"], "Fit should succeed"
        assert "statistics" in result, "Should have statistics"
        assert "parameters" in result, "Should have parameters"

    def test_parameter_consistency(self):
        """Test that parameters remain consistent across operations."""
        par_file = Path("data/NGC6440E.solved.par")
        tim_file = Path("data/NGC6440E.solved.tim")

        if not par_file.exists() or not tim_file.exists():
            pytest.skip("Test data files not available")

        # Create pulsar
        pulsar = VelaPulsar(par_file, tim_file)

        # Get initial parameters
        initial_f0 = pulsar.get_parameter_value("F0")
        initial_f1 = pulsar.get_parameter_value("F1")

        # Test parameter setting and getting
        new_f0 = 200.0 * u.Hz
        pulsar.set_parameter_value("F0", new_f0)

        # Check that the parameter was updated
        updated_f0 = pulsar.get_parameter_value("F0")
        assert abs(updated_f0.value - 200.0) < 1e-10, "F0 should be updated"

        # Check that other parameters are unchanged
        current_f1 = pulsar.get_parameter_value("F1")
        assert abs(current_f1.value - initial_f1.value) < 1e-10, "F1 should be unchanged"

        # Restore original values
        pulsar.set_parameter_value("F0", initial_f0)
        pulsar.set_parameter_value("F1", initial_f1)
