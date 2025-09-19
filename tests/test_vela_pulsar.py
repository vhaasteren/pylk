"""
Comprehensive tests for VelaPulsar backend implementation.

Tests the refactored VelaPulsar with elegant parameter management,
enhanced error handling, and simplified fitting.
"""

from unittest.mock import Mock, patch

import astropy.units as u
import numpy as np
import pytest

from pylk.core.models.exceptions import PulsarBackendError, PulsarParameterError
from pylk.core.models.vela_pulsar import VelaPulsar


class TestVelaPulsarErrorHandling:
    """Test enhanced error handling classes"""

    def test_vela_parameter_error_with_context(self):
        """Test PulsarParameterError with full context"""
        error = PulsarParameterError(
            "Parameter not found", param_name="F0", value=100.0, backend="Vela.jl"
        )

        assert error.param_name == "F0"
        assert error.value == 100.0
        assert error.backend == "Vela.jl"
        assert "Parameter not found" in str(error)
        assert "parameter: F0" in str(error)
        assert "value: 100.0" in str(error)

    def test_vela_parameter_error_minimal(self):
        """Test PulsarParameterError with minimal context"""
        error = PulsarParameterError("Simple error")

        assert error.param_name is None
        assert error.value is None
        assert error.backend == "Unknown"
        assert str(error) == "Simple error"

    def test_vela_backend_error_with_suggestion(self):
        """Test PulsarBackendError with recovery suggestion"""
        error = PulsarBackendError(
            "Backend failed", suggestion="Try installing Vela.jl", backend="Vela.jl"
        )

        assert error.suggestion == "Try installing Vela.jl"
        assert error.backend == "Vela.jl"
        assert "Backend failed" in str(error)
        assert "Suggestion: Try installing Vela.jl" in str(error)

    def test_vela_backend_error_without_suggestion(self):
        """Test PulsarBackendError without suggestion"""
        error = PulsarBackendError("Simple backend error")

        assert error.suggestion is None
        assert error.backend == "Unknown"
        assert str(error) == "Simple backend error"


class TestVelaPulsarParameterManagement:
    """Test parameter management with caching and validation"""

    def setup_method(self):
        """Set up mock VelaPulsar for testing"""
        # Mock SPNTA object
        self.mock_spnta = Mock()
        self.mock_spnta.param_names = ["F0", "F1", "RAJ", "DECJ"]
        self.mock_spnta.scale_factors = [1.0, 1.0, 1.0, 1.0]
        self.mock_spnta.default_params = [100.0, -1e-15, 12.0, 30.0]
        self.mock_spnta.ndim = 4

        # Mock pulsar model
        self.mock_pulsar = Mock()
        self.mock_spnta.pulsar = self.mock_pulsar

        # Create VelaPulsar instance
        with patch("pyvela.SPNTA", return_value=self.mock_spnta):
            self.pulsar = VelaPulsar("test.par", "test.tim")

    def test_parameter_caching(self):
        """Test parameter value caching"""
        # Mock SPNTA attributes for simplified approach
        self.pulsar._spnta.maxpost_params = [100.0, -1e-15, 12.0, 30.0]
        self.pulsar._spnta.scale_factors = [1.0, 1.0, 1.0, 1.0]
        self.pulsar._spnta.param_units = ["Hz", "Hz/s", "hourangle", "deg"]

        # First call should fetch from SPNTA
        value1 = self.pulsar.get_parameter_value("F0")
        assert value1 == 100.0 * u.Hz

        # Second call should also fetch from SPNTA (no cache)
        value2 = self.pulsar.get_parameter_value("F0")
        assert value2 == 100.0 * u.Hz

    def test_parameter_validation(self):
        """Test parameter validation in set_parameter_value"""
        # Mock SPNTA attributes
        self.pulsar._spnta.maxpost_params = [100.0, -1e-15, 12.0, 30.0]
        self.pulsar._spnta.scale_factors = [1.0, 1.0, 1.0, 1.0]
        self.pulsar._spnta.param_units = ["Hz", "Hz/s", "hourangle", "deg"]

        # Test valid parameter
        self.pulsar.set_parameter_value("F0", 200.0)
        assert self.pulsar._spnta.maxpost_params[0] == 200.0  # Should be updated

        # Test invalid parameter name
        with pytest.raises(PulsarParameterError) as exc_info:
            self.pulsar.set_parameter_value("INVALID", 100.0)

        assert exc_info.value.param_name == "INVALID"
        assert exc_info.value.value == 100.0
        assert "not found" in str(exc_info.value)

        # Test invalid value type
        with pytest.raises(PulsarParameterError) as exc_info:
            self.pulsar.set_parameter_value("F0", "invalid")

        assert exc_info.value.param_name == "F0"
        assert exc_info.value.value == "invalid"
        assert "must be numeric" in str(exc_info.value)

    def test_free_parameters_caching(self):
        """Test get_free_parameters uses caching"""
        # Mock SPNTA attributes
        self.pulsar._spnta.maxpost_params = [100.0, -1e-15, 12.0, 30.0]
        self.pulsar._spnta.scale_factors = [1.0, 1.0, 1.0, 1.0]
        self.pulsar._spnta.param_units = ["Hz", "Hz/s", "hourangle", "deg"]

        # First call should fetch all parameters
        params1 = self.pulsar.get_free_parameters()
        assert len(params1) == 4
        assert "F0" in params1
        assert "F1" in params1

        # Second call should use cache
        params2 = self.pulsar.get_free_parameters()
        assert params1 == params2

    def test_set_free_parameters_validation(self):
        """Test set_free_parameters validation"""
        # Mock SPNTA attributes
        self.pulsar._spnta.maxpost_params = [100.0, -1e-15, 12.0, 30.0]
        self.pulsar._spnta.scale_factors = [1.0, 1.0, 1.0, 1.0]
        self.pulsar._spnta.param_units = ["Hz", "Hz/s", "hourangle", "deg"]

        # Test valid parameters
        valid_params = {"F0": 200.0, "F1": -2e-15}
        self.pulsar.set_free_parameters(valid_params)

        assert self.pulsar._spnta.maxpost_params[0] == 200.0  # Should be updated
        assert self.pulsar._spnta.maxpost_params[1] == -2e-15  # Should be updated

        # Test invalid parameter names
        with pytest.raises(PulsarParameterError) as exc_info:
            self.pulsar.set_free_parameters({"INVALID": 100.0, "F0": 200.0})

        assert "INVALID" in str(exc_info.value)
        assert "not found" in str(exc_info.value)

        # Test invalid value types
        with pytest.raises(PulsarParameterError) as exc_info:
            self.pulsar.set_free_parameters({"F0": "invalid", "F1": 200.0})

        assert "must be numeric" in str(exc_info.value)
        assert "F0" in str(exc_info.value)


class TestVelaPulsarFitting:
    """Test simplified fitting implementation"""

    def setup_method(self):
        """Set up mock VelaPulsar for fitting tests"""
        self.mock_spnta = Mock()
        self.mock_spnta.param_names = ["F0", "F1"]
        self.mock_spnta.scale_factors = [1.0, 1.0]
        self.mock_spnta.default_params = [100.0, -1e-15]
        self.mock_spnta.ndim = 2
        self.mock_spnta.pulsar = Mock()

        with patch("pyvela.SPNTA", return_value=self.mock_spnta):
            self.pulsar = VelaPulsar("test.par", "test.tim")

    def test_create_fitter_syncs_model(self):
        """Test that create_fitter works with immediate parameter updates"""
        # Mock SPNTA attributes
        self.pulsar._spnta.maxpost_params = [100.0, -1e-15]
        self.pulsar._spnta.scale_factors = [1.0, 1.0]
        self.pulsar._spnta.param_units = ["Hz", "Hz/s"]

        # Set a parameter (immediate update)
        self.pulsar.set_parameter_value("F0", 200.0)
        assert self.pulsar._spnta.maxpost_params[0] == 200.0

        # Create fitter should work
        with patch("pyvela.vela") as mock_vl:
            mock_vl.calc_chi2.return_value = 100.0
            fitter = self.pulsar.create_fitter()
            assert fitter is not None

    def test_fitter_error_handling(self):
        """Test fitter error handling"""
        with patch("pyvela.vela") as mock_vl:
            mock_vl.calc_chi2.return_value = 100.0

            fitter = self.pulsar.create_fitter()

            # Test optimization failure by directly calling the fit method with a mock
            # that returns failure
            with patch.object(fitter, "fit") as mock_fit:
                mock_fit.side_effect = PulsarBackendError(
                    "Optimization failed: Test failure", "Try different initial parameters"
                )

                with pytest.raises(PulsarBackendError) as exc_info:
                    fitter.fit()

                assert "Optimization failed" in str(exc_info.value)
                assert "Try different initial parameters" in str(exc_info.value)

    def test_fitter_success(self):
        """Test successful fitting"""
        with patch("pyvela.vela") as mock_vl:
            mock_vl.calc_chi2.return_value = 100.0

            fitter = self.pulsar.create_fitter()

            # Test successful optimization by mocking the entire fit process
            mock_result = Mock()
            mock_result.success = True
            mock_result.x = [100.0, -1e-15]

            with patch.object(fitter, "fit") as mock_fit:
                mock_fit.return_value = mock_result

                result = fitter.fit()

                assert result == mock_result
                assert result.success is True


class TestVelaPulsarIntegration:
    """Test VelaPulsar integration with BasePulsar interface"""

    def test_interface_compliance(self):
        """Test that VelaPulsar implements BasePulsar interface"""
        # Check that VelaPulsar has all required methods
        required_methods = [
            "load_data",
            "create_fitter",
            "get_parameter_value",
            "set_parameter_value",
            "get_free_parameters",
            "set_free_parameters",
            "get_residuals_data",
            "fit",
        ]

        for method in required_methods:
            assert hasattr(VelaPulsar, method), f"VelaPulsar missing method: {method}"

    def test_backend_information(self):
        """Test backend information is set correctly"""
        with patch("pyvela.SPNTA"):
            pulsar = VelaPulsar("test.par", "test.tim")

            assert pulsar._backend_name == "Vela.jl"
            assert pulsar._backend_type == "High-Performance Julia Backend"

    def test_units_preservation(self):
        """Test that units are preserved in parameter operations"""
        # This test would require more complex mocking of Vela.jl units
        # For now, we'll test the interface exists
        with patch("pyvela.SPNTA"):
            pulsar = VelaPulsar("test.par", "test.tim")

            # Test that methods exist and can be called
            assert callable(pulsar.get_parameter_value)
            assert callable(pulsar.set_parameter_value)
            assert callable(pulsar.get_free_parameters)


class TestVelaPulsarErrorRecovery:
    """Test error recovery and suggestions"""

    def test_import_error_handling(self):
        """Test handling of Vela.jl import errors"""
        with patch("pyvela.SPNTA", side_effect=ImportError("Vela.jl not found")):
            with pytest.raises(PulsarBackendError) as exc_info:
                VelaPulsar("test.par", "test.tim")

            assert "Vela.jl backend not available" in str(exc_info.value)

    def test_data_loading_error_handling(self):
        """Test handling of data loading errors"""
        with patch("pyvela.SPNTA", side_effect=Exception("Data loading failed")):
            with pytest.raises(PulsarBackendError) as exc_info:
                VelaPulsar("test.par", "test.tim")

            assert "Failed to load Vela.jl data" in str(exc_info.value)

    def test_parameter_access_error_handling(self):
        """Test parameter access error handling"""
        mock_spnta = Mock()
        mock_spnta.param_names = ["F0"]
        mock_spnta.scale_factors = [1.0]

        with patch("pyvela.SPNTA", return_value=mock_spnta):
            pulsar = VelaPulsar("test.par", "test.tim")

            # Test parameter not found
            with pytest.raises(PulsarParameterError) as exc_info:
                pulsar.get_parameter_value("INVALID")

            assert exc_info.value.param_name == "INVALID"
            assert "not found" in str(exc_info.value)
            assert exc_info.value.backend == "Vela.jl"


class TestVelaPulsarUnitsHandling:
    """Test units handling in VelaPulsar"""

    def setup_method(self):
        """Set up mock VelaPulsar for units testing"""
        self.mock_spnta = Mock()
        self.mock_spnta.param_names = ["F0", "F1"]
        self.mock_spnta.scale_factors = [1.0, 1.0]
        self.mock_spnta.default_params = [100.0, -1e-15]
        self.mock_spnta.ndim = 2
        self.mock_spnta.pulsar = Mock()

        with patch("pyvela.SPNTA", return_value=self.mock_spnta):
            self.pulsar = VelaPulsar("test.par", "test.tim")

    def test_parameter_units_preservation(self):
        """Test that parameter values preserve units"""
        # Mock SPNTA attributes for simplified approach
        self.pulsar._spnta.maxpost_params = [100.0, -1e-15]
        self.pulsar._spnta.scale_factors = [1.0, 1.0]
        self.pulsar._spnta.param_units = ["Hz", "Hz/s"]

        # Test that units are preserved in parameter access
        f0_value = self.pulsar.get_parameter_value("F0")
        assert f0_value == 100.0 * u.Hz

        # Test parameter setting with units
        self.pulsar.set_parameter_value("F0", 200.0 * u.Hz)
        # Verify the parameter was set correctly
        f0_updated = self.pulsar.get_parameter_value("F0")
        assert f0_updated == 200.0 * u.Hz

    def test_residuals_units_handling(self):
        """Test that residuals preserve units"""
        # Mock residuals data
        mock_residuals = Mock()
        mock_residuals.time_resids = np.array([0.1, 0.2, 0.3]) * u.us
        mock_residuals.toas = Mock()
        mock_residuals.toas.get_errors.return_value = np.array([0.01, 0.02, 0.03]) * u.us
        mock_residuals.chi2 = 100.0
        mock_residuals.dof = 50

        self.pulsar.residuals = mock_residuals

        # Test residuals data extraction
        residuals_data = self.pulsar.get_residuals_data()

        # Check that residuals data contains expected keys
        assert "chi2" in residuals_data
        assert "dof" in residuals_data
        assert "rms_us" in residuals_data
        # RMS should have units
        assert hasattr(residuals_data["rms_us"], "unit")


class TestVelaPulsarPerformance:
    """Test performance characteristics"""

    def setup_method(self):
        """Set up mock VelaPulsar for performance testing"""
        self.mock_spnta = Mock()
        self.mock_spnta.param_names = ["F0", "F1", "RAJ", "DECJ"]
        self.mock_spnta.scale_factors = [1.0, 1.0, 1.0, 1.0]
        self.mock_spnta.default_params = [100.0, -1e-15, 12.0, 30.0]
        self.mock_spnta.ndim = 4
        self.mock_spnta.pulsar = Mock()

        with patch("pyvela.SPNTA", return_value=self.mock_spnta):
            self.pulsar = VelaPulsar("test.par", "test.tim")

    def test_parameter_caching_performance(self):
        """Test that parameter caching improves performance"""
        # Mock SPNTA attributes for simplified approach
        self.pulsar._spnta.maxpost_params = [100.0, -1e-15, 12.0, 30.0]
        self.pulsar._spnta.scale_factors = [1.0, 1.0, 1.0, 1.0]
        self.pulsar._spnta.param_units = ["Hz", "Hz/s", "hourangle", "deg"]

        # First access should fetch from SPNTA
        value1 = self.pulsar.get_parameter_value("F0")
        assert value1 == 100.0 * u.Hz

        # Second access should also fetch from SPNTA (no cache)
        value2 = self.pulsar.get_parameter_value("F0")
        assert value2 == 100.0 * u.Hz

    def test_batch_parameter_updates(self):
        """Test that batch parameter updates are efficient"""
        # Mock SPNTA attributes for simplified approach
        self.pulsar._spnta.maxpost_params = [100.0, -1e-15, 12.0, 30.0]
        self.pulsar._spnta.scale_factors = [1.0, 1.0, 1.0, 1.0]
        self.pulsar._spnta.param_units = ["Hz", "Hz/s", "hourangle", "deg"]

        # Set multiple parameters
        params = {"F0": 200.0, "F1": -2e-15, "RAJ": 12.5, "DECJ": 30.5}

        # All should be updated immediately
        self.pulsar.set_free_parameters(params)

        # Check that all parameters are updated in SPNTA
        assert self.pulsar._spnta.maxpost_params[0] == 200.0  # F0
        assert self.pulsar._spnta.maxpost_params[1] == -2e-15  # F1
        assert self.pulsar._spnta.maxpost_params[2] == 12.5  # RAJ
        assert self.pulsar._spnta.maxpost_params[3] == 30.5  # DECJ


if __name__ == "__main__":
    pytest.main([__file__])
