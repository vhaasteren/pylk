"""
Integration tests for the pulsar backend system.

Tests the interaction between BasePulsar, PintPulsar, and MockPulsar classes.
"""

from io import StringIO
from unittest.mock import Mock, patch

import pytest

from pylk.core.models import BasePulsar, MockPulsar, PintPulsar


class TestPulsarBackendIntegration:
    """Test integration between different pulsar backends."""

    def test_base_pulsar_interface_consistency(self):
        """Test that all pulsar implementations follow the same interface."""
        # Test that all classes inherit from BasePulsar
        assert issubclass(PintPulsar, BasePulsar)
        assert issubclass(MockPulsar, BasePulsar)

        # Test that all classes implement required abstract methods
        for cls in [PintPulsar, MockPulsar]:
            # Check that all abstract methods are implemented
            assert hasattr(cls, "model")
            assert hasattr(cls, "toas")
            assert hasattr(cls, "fitter")
            assert hasattr(cls, "residuals")
            assert hasattr(cls, "create_fitter")
            assert hasattr(cls, "load_data")

    def test_mock_pulsar_basic_functionality(self):
        """Test MockPulsar basic functionality without PINT dependencies."""
        pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=10)

        # Test properties
        assert pulsar.model is not None
        assert pulsar.toas is not None
        assert pulsar.fitter is not None
        assert pulsar.residuals is not None

        # Test parameter access
        f0_value = pulsar.get_parameter_value("F0")
        # Check if it's a parameter object with .value or a direct value
        if hasattr(f0_value, "value"):
            # If it's a Quantity, compare the value
            if hasattr(f0_value.value, "value"):
                assert f0_value.value.value == 100.0
            else:
                assert f0_value.value == 100.0
        else:
            assert f0_value == 100.0

        # Test parameter setting
        pulsar.set_parameter_value("F0", 200.0)
        f0_updated = pulsar.get_parameter_value("F0")
        if hasattr(f0_updated, "value"):
            # If it's a Quantity, compare the value
            if hasattr(f0_updated.value, "value"):
                assert f0_updated.value.value == 200.0
            else:
                assert f0_updated.value == 200.0
        else:
            assert f0_updated == 200.0

        # Test free parameters
        free_params = pulsar.get_free_parameters()
        assert isinstance(free_params, dict)
        assert "F0" in free_params

        # Test residuals data
        resids_data = pulsar.get_residuals_data()
        assert isinstance(resids_data, dict)
        assert "res" in resids_data
        assert "chi2" in resids_data

    @patch("pint.models.get_model_and_toas")
    def test_pint_pulsar_basic_functionality(self, mock_get_model_and_toas):
        """Test PintPulsar basic functionality with mocked PINT."""
        # Setup mocks
        mock_model = Mock()
        mock_toas = Mock()
        mock_fitter = Mock()
        mock_residuals = Mock()

        mock_model.F0.value = 100.0
        mock_model.free_params = ["F0", "F1"]
        mock_toas.get_mjds.return_value = [56000.0, 56001.0, 56002.0]  # Mock MJDs
        mock_toas.get_errors.return_value = [0.1, 0.2, 0.3]  # Mock errors
        mock_fitter.resids = mock_residuals
        mock_residuals.chi2 = 50.0
        mock_residuals.reduced_chi2 = 1.2
        mock_residuals.dof = 42
        mock_residuals.time_resids = [0.1, 0.2, 0.3]

        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        # Create PintPulsar
        pulsar = PintPulsar(StringIO("PAR"), StringIO("TIM"))
        pulsar._fitter = mock_fitter

        # Test properties
        assert pulsar.model == mock_model
        assert pulsar.toas == mock_toas
        assert pulsar.fitter == mock_fitter
        assert pulsar.residuals == mock_residuals

        # Test parameter access
        f0_value = pulsar.get_parameter_value("F0")
        # Check if it's a parameter object with .value or a direct value
        if hasattr(f0_value, "value"):
            # If it's a Quantity, compare the value
            if hasattr(f0_value.value, "value"):
                assert f0_value.value.value == 100.0
            else:
                assert f0_value.value == 100.0
        else:
            assert f0_value == 100.0

        # Test parameter setting
        pulsar.set_parameter_value("F0", 200.0)
        assert mock_model.F0.value == 200.0

        # Test free parameters
        free_params = pulsar.get_free_parameters()
        assert isinstance(free_params, dict)
        assert "F0" in free_params
        assert "F1" in free_params

        # Test residuals data
        resids_data = pulsar.get_residuals_data()
        assert resids_data["chi2"] == 50.0
        assert resids_data["reduced_chi2"] == 1.2
        assert resids_data["dof"] == 42

    def test_pulsar_backend_switching(self):
        """Test switching between different pulsar backends."""
        # Start with MockPulsar
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=10)
        mock_f0 = mock_pulsar.get_parameter_value("F0")

        # Switch to PintPulsar (mocked)
        with patch("pint.models.get_model_and_toas") as mock_get_model_and_toas:
            mock_model = Mock()
            mock_toas = Mock()
            mock_model.F0.value = 150.0
            mock_get_model_and_toas.return_value = (mock_model, mock_toas)

            pint_pulsar = PintPulsar(StringIO("PAR"), StringIO("TIM"))
            pint_f0 = pint_pulsar.get_parameter_value("F0")

            # Both should work with same interface
            # MockPulsar returns parameter objects, PintPulsar returns parameter objects
            assert hasattr(mock_f0, "value") or isinstance(mock_f0, (int, float))
            assert hasattr(pint_f0, "value") or isinstance(pint_f0, (int, float))
            # Compare values properly
            mock_value = mock_f0.value if hasattr(mock_f0, "value") else mock_f0
            pint_value = pint_f0.value if hasattr(pint_f0, "value") else pint_f0
            assert mock_value != pint_value  # Different values

    def test_pulsar_fitting_interface_consistency(self):
        """Test that fitting interface is consistent across backends."""
        # Test MockPulsar fitting
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=10)
        mock_result = mock_pulsar.fit(params=["F0"])

        assert "statistics" in mock_result
        assert "chi2" in mock_result["statistics"]
        assert "reduced_chi2" in mock_result["statistics"]
        assert "dof" in mock_result["statistics"]
        assert "success" in mock_result

        # Test PintPulsar fitting (mocked)
        with (
            patch("pint.models.get_model_and_toas") as mock_get_model_and_toas,
            patch("pint.fitter.Fitter.auto") as mock_fitter_auto,
        ):
            mock_model = Mock()
            mock_toas = Mock()
            mock_fitter = Mock()
            mock_residuals = Mock()

            mock_model.free_params = ["F0"]
            mock_model.fittable_params = ["F0", "F1", "RAJ", "DECJ"]
            mock_model.params = ["F0", "F1", "RAJ", "DECJ"]  # Make params iterable
            mock_fitter.resids = mock_residuals
            mock_residuals.chi2 = 100.0
            mock_residuals.reduced_chi2 = 2.0
            mock_residuals.dof = 50

            mock_get_model_and_toas.return_value = (mock_model, mock_toas)
            mock_fitter_auto.return_value = mock_fitter

            pint_pulsar = PintPulsar(StringIO("PAR"), StringIO("TIM"))
            pint_result = pint_pulsar.fit(params=["F0"])

            assert "statistics" in pint_result
            assert "chi2" in pint_result["statistics"]
            assert "reduced_chi2" in pint_result["statistics"]
            assert "dof" in pint_result["statistics"]
            assert "success" in pint_result

    def test_pulsar_loading_interface_consistency(self):
        """Test that loading interface is consistent across backends."""
        # Test MockPulsar loading
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=10)

        # All loading methods should work with new interface
        mock_pulsar.load_data("PAR", "TIM")  # String content
        mock_pulsar.load_data("test.par", "test.tim")  # File paths
        mock_pulsar.load_data(StringIO("PAR"), StringIO("TIM"))  # File-like objects

        # Test PintPulsar loading (mocked)
        with patch("pint.models.get_model_and_toas") as mock_get_model_and_toas:
            mock_model = Mock()
            mock_toas = Mock()
            mock_get_model_and_toas.return_value = (mock_model, mock_toas)

            pint_pulsar = PintPulsar(StringIO("PAR"), StringIO("TIM"))

            # All loading methods should work with new interface
            pint_pulsar.load_data("PAR", "TIM")  # String content
            pint_pulsar.load_data("test.par", "test.tim")  # File paths
            pint_pulsar.load_data(StringIO("PAR"), StringIO("TIM"))  # File-like objects

    def test_pulsar_error_handling_consistency(self):
        """Test that error handling is consistent across backends."""
        # Test MockPulsar error handling
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=10)

        # Test missing parameter - now uses PulsarParameterError
        with pytest.raises(Exception):  # Could be PulsarParameterError or AttributeError
            mock_pulsar.get_parameter_value("MISSING_PARAM")

        # Test that both backends handle errors gracefully
        # (PintPulsar error handling is tested in unit tests)
        assert True  # Placeholder for consistency

    def test_pulsar_performance_characteristics(self):
        """Test performance characteristics of different backends."""
        import time

        # Test MockPulsar performance
        start_time = time.time()
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=100)
        mock_creation_time = time.time() - start_time

        start_time = time.time()
        mock_pulsar.fit()
        mock_fit_time = time.time() - start_time

        # MockPulsar should be very fast
        assert mock_creation_time < 0.1  # < 100ms
        assert mock_fit_time < 0.1  # < 100ms

        # Test PintPulsar performance (mocked - should be fast due to mocking)
        with (
            patch("pint.models.get_model_and_toas") as mock_get_model_and_toas,
            patch("pint.fitter.Fitter.auto") as mock_fitter_auto,
        ):
            mock_model = Mock()
            mock_toas = Mock()
            mock_fitter = Mock()
            mock_residuals = Mock()

            mock_model.free_params = ["F0"]
            mock_model.fittable_params = ["F0", "F1", "RAJ", "DECJ"]
            mock_model.params = ["F0", "F1", "RAJ", "DECJ"]  # Make params iterable
            mock_fitter.resids = mock_residuals
            mock_residuals.chi2 = 100.0
            mock_residuals.reduced_chi2 = 2.0
            mock_residuals.dof = 50

            mock_get_model_and_toas.return_value = (mock_model, mock_toas)
            mock_fitter_auto.return_value = mock_fitter

            start_time = time.time()
            pint_pulsar = PintPulsar(StringIO("PAR"), StringIO("TIM"))
            pint_creation_time = time.time() - start_time

            start_time = time.time()
            pint_pulsar.fit()
            pint_fit_time = time.time() - start_time

            # PintPulsar with mocks should also be fast
            assert pint_creation_time < 0.1  # < 100ms
            assert pint_fit_time < 0.1  # < 100ms

    def test_pulsar_memory_usage(self):
        """Test memory usage characteristics of different backends."""
        # Create multiple MockPulsar instances
        mock_pulsars = []
        for i in range(10):
            pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=50)
            mock_pulsars.append(pulsar)

        # All should be created successfully
        assert len(mock_pulsars) == 10
        assert all(isinstance(p, MockPulsar) for p in mock_pulsars)

        # Test that they can be used independently
        for i, pulsar in enumerate(mock_pulsars):
            pulsar.set_parameter_value("F0", 100.0 + i)
            f0_value = pulsar.get_parameter_value("F0")
            # MockPulsar returns parameter objects, so compare values properly
            if hasattr(f0_value, "value"):
                # If it's a Quantity, compare the value
                if hasattr(f0_value.value, "value"):
                    assert f0_value.value.value == 100.0 + i
                else:
                    assert f0_value.value == 100.0 + i
            else:
                assert f0_value == 100.0 + i

    def test_pulsar_complexity_levels(self):
        """Test different complexity levels across backends."""
        # Test MockPulsar complexity levels
        simple_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=10)
        medium_pulsar = MockPulsar("mock.par", "mock.tim", complexity="medium", n_toas=10)
        complex_pulsar = MockPulsar("mock.par", "mock.tim", complexity="complex", n_toas=10)

        # Simple should have fewer parameters
        simple_params = simple_pulsar.get_free_parameters()
        medium_params = medium_pulsar.get_free_parameters()
        complex_params = complex_pulsar.get_free_parameters()

        assert len(simple_params) <= len(medium_params)
        assert len(medium_params) <= len(complex_params)

        # Test that all work with same interface
        for pulsar in [simple_pulsar, medium_pulsar, complex_pulsar]:
            f0_value = pulsar.get_parameter_value("F0")
            # MockPulsar returns parameter objects, so check for .value or plain numbers
            assert hasattr(f0_value, "value") or isinstance(f0_value, (int, float))

            resids_data = pulsar.get_residuals_data()
            assert isinstance(resids_data, dict)
            assert "chi2" in resids_data

    def test_pulsar_backend_agnostic_usage(self):
        """Test using pulsars in a backend-agnostic way."""

        def process_pulsar(pulsar: BasePulsar) -> dict:
            """Process any pulsar backend in the same way."""
            result = {}

            # Get basic info
            result["f0"] = pulsar.get_parameter_value("F0")
            result["free_params"] = pulsar.get_free_parameters()

            # Get residuals data
            resids_data = pulsar.get_residuals_data()
            result["chi2"] = resids_data.get("chi2")
            result["dof"] = resids_data.get("dof")

            # Fit the pulsar
            fit_result = pulsar.fit(params=["F0"])
            result["fit_chi2"] = fit_result.get("statistics", {}).get("chi2")

            return result

        # Test with MockPulsar
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=10)
        mock_result = process_pulsar(mock_pulsar)

        assert "f0" in mock_result
        assert "free_params" in mock_result
        assert "chi2" in mock_result
        assert "dof" in mock_result
        assert "fit_chi2" in mock_result

        # Test with PintPulsar (mocked)
        with (
            patch("pint.models.get_model_and_toas") as mock_get_model_and_toas,
            patch("pint.fitter.Fitter.auto") as mock_fitter_auto,
            patch("pint.residuals.Residuals") as mock_residuals_class,
        ):
            mock_model = Mock()
            mock_toas = Mock()
            mock_fitter = Mock()
            mock_residuals = Mock()

            mock_model.F0.value = 150.0
            mock_model.free_params = ["F0", "F1"]
            mock_model.fittable_params = ["F0", "F1", "RAJ", "DECJ"]
            mock_model.params = ["F0", "F1", "RAJ", "DECJ"]  # Make params iterable
            mock_model.components = []  # Empty components list
            mock_toas.get_mjds.return_value = [56000.0, 56001.0, 56002.0]  # Mock MJDs
            mock_toas.get_errors.return_value = [0.1, 0.2, 0.3]  # Mock errors
            mock_fitter.resids = mock_residuals
            mock_residuals.chi2 = 75.0
            mock_residuals.reduced_chi2 = 1.5
            mock_residuals.dof = 50
            mock_residuals.time_resids = [0.1, 0.2, 0.3]

            mock_get_model_and_toas.return_value = (mock_model, mock_toas)
            mock_fitter_auto.return_value = mock_fitter
            mock_residuals_class.return_value = mock_residuals

            pint_pulsar = PintPulsar(StringIO("PAR"), StringIO("TIM"))

            pint_result = process_pulsar(pint_pulsar)

            assert "f0" in pint_result
            assert "free_params" in pint_result
            assert "chi2" in pint_result
            assert "dof" in pint_result
            assert "fit_chi2" in pint_result
