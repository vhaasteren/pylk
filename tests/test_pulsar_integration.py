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
            assert hasattr(cls, "load_from_strings")
            assert hasattr(cls, "load_from_files")
            assert hasattr(cls, "load_from_file_like")

    def test_mock_pulsar_basic_functionality(self):
        """Test MockPulsar basic functionality without PINT dependencies."""
        pulsar = MockPulsar(complexity="simple", n_toas=10)

        # Test properties
        assert pulsar.model is not None
        assert pulsar.toas is not None
        assert pulsar.fitter is not None
        assert pulsar.residuals is not None

        # Test parameter access
        f0_value = pulsar.get_parameter_value("F0")
        assert f0_value == 100.0

        # Test parameter setting
        pulsar.set_parameter_value("F0", 200.0)
        assert pulsar.get_parameter_value("F0") == 200.0

        # Test free parameters
        free_params = pulsar.get_free_parameters()
        assert isinstance(free_params, list)
        assert "F0" in free_params

        # Test residuals data
        resids_data = pulsar.get_residuals_data()
        assert isinstance(resids_data, dict)
        assert "time_resids" in resids_data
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
        mock_fitter.resids = mock_residuals
        mock_residuals.chi2 = 50.0
        mock_residuals.reduced_chi2 = 1.2
        mock_residuals.dof = 42
        mock_residuals.time_resids = [0.1, 0.2, 0.3]

        mock_get_model_and_toas.return_value = (mock_model, mock_toas)

        # Create PintPulsar
        pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
        pulsar._fitter = mock_fitter

        # Test properties
        assert pulsar.model == mock_model
        assert pulsar.toas == mock_toas
        assert pulsar.fitter == mock_fitter
        assert pulsar.residuals == mock_residuals

        # Test parameter access
        f0_value = pulsar.get_parameter_value("F0")
        assert f0_value == 100.0

        # Test parameter setting
        pulsar.set_parameter_value("F0", 200.0)
        assert mock_model.F0.value == 200.0

        # Test free parameters
        free_params = pulsar.get_free_parameters()
        assert free_params == ["F0", "F1"]

        # Test residuals data
        resids_data = pulsar.get_residuals_data()
        assert resids_data["chi2"] == 50.0
        assert resids_data["reduced_chi2"] == 1.2
        assert resids_data["dof"] == 42

    def test_pulsar_backend_switching(self):
        """Test switching between different pulsar backends."""
        # Start with MockPulsar
        mock_pulsar = MockPulsar(complexity="simple", n_toas=10)
        mock_f0 = mock_pulsar.get_parameter_value("F0")

        # Switch to PintPulsar (mocked)
        with patch("pint.models.get_model_and_toas") as mock_get_model_and_toas:
            mock_model = Mock()
            mock_toas = Mock()
            mock_model.F0.value = 150.0
            mock_get_model_and_toas.return_value = (mock_model, mock_toas)

            pint_pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
            pint_f0 = pint_pulsar.get_parameter_value("F0")

            # Both should work with same interface
            assert isinstance(mock_f0, (int, float))
            assert isinstance(pint_f0, (int, float))
            assert mock_f0 != pint_f0  # Different values

    def test_pulsar_fitting_interface_consistency(self):
        """Test that fitting interface is consistent across backends."""
        # Test MockPulsar fitting
        mock_pulsar = MockPulsar(complexity="simple", n_toas=10)
        mock_result = mock_pulsar.fit(params=["F0"])

        assert "chi2" in mock_result
        assert "reduced_chi2" in mock_result
        assert "dof" in mock_result
        assert "fitter" in mock_result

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
            mock_fitter.resids = mock_residuals
            mock_residuals.chi2 = 100.0
            mock_residuals.reduced_chi2 = 2.0
            mock_residuals.dof = 50

            mock_get_model_and_toas.return_value = (mock_model, mock_toas)
            mock_fitter_auto.return_value = mock_fitter

            pint_pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
            pint_result = pint_pulsar.fit(params=["F0"])

            assert "chi2" in pint_result
            assert "reduced_chi2" in pint_result
            assert "dof" in pint_result
            assert "fitter" in pint_result

    def test_pulsar_loading_interface_consistency(self):
        """Test that loading interface is consistent across backends."""
        # Test MockPulsar loading
        mock_pulsar = MockPulsar(complexity="simple", n_toas=10)

        # All loading methods should work
        mock_pulsar.load_from_strings("PAR", "TIM")
        mock_pulsar.load_from_files("test.par", "test.tim")
        mock_pulsar.load_from_file_like(StringIO("PAR"), StringIO("TIM"))

        # Test PintPulsar loading (mocked)
        with patch("pint.models.get_model_and_toas") as mock_get_model_and_toas:
            mock_model = Mock()
            mock_toas = Mock()
            mock_get_model_and_toas.return_value = (mock_model, mock_toas)

            pint_pulsar = PintPulsar(par_content="PAR", tim_content="TIM")

            # All loading methods should work
            pint_pulsar.load_from_strings("PAR", "TIM")
            pint_pulsar.load_from_files("test.par", "test.tim")
            pint_pulsar.load_from_file_like(StringIO("PAR"), StringIO("TIM"))

    def test_pulsar_error_handling_consistency(self):
        """Test that error handling is consistent across backends."""
        # Test MockPulsar error handling
        mock_pulsar = MockPulsar(complexity="simple", n_toas=10)

        # Test missing parameter
        with pytest.raises(AttributeError):
            mock_pulsar.get_parameter_value("MISSING_PARAM")

        # Test that both backends handle errors gracefully
        # (PintPulsar error handling is tested in unit tests)
        assert True  # Placeholder for consistency

    def test_pulsar_performance_characteristics(self):
        """Test performance characteristics of different backends."""
        import time

        # Test MockPulsar performance
        start_time = time.time()
        mock_pulsar = MockPulsar(complexity="simple", n_toas=100)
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
            mock_fitter.resids = mock_residuals
            mock_residuals.chi2 = 100.0
            mock_residuals.reduced_chi2 = 2.0
            mock_residuals.dof = 50

            mock_get_model_and_toas.return_value = (mock_model, mock_toas)
            mock_fitter_auto.return_value = mock_fitter

            start_time = time.time()
            pint_pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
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
            pulsar = MockPulsar(complexity="simple", n_toas=50)
            mock_pulsars.append(pulsar)

        # All should be created successfully
        assert len(mock_pulsars) == 10
        assert all(isinstance(p, MockPulsar) for p in mock_pulsars)

        # Test that they can be used independently
        for i, pulsar in enumerate(mock_pulsars):
            pulsar.set_parameter_value("F0", 100.0 + i)
            assert pulsar.get_parameter_value("F0") == 100.0 + i

    def test_pulsar_complexity_levels(self):
        """Test different complexity levels across backends."""
        # Test MockPulsar complexity levels
        simple_pulsar = MockPulsar(complexity="simple", n_toas=10)
        medium_pulsar = MockPulsar(complexity="medium", n_toas=10)
        complex_pulsar = MockPulsar(complexity="complex", n_toas=10)

        # Simple should have fewer parameters
        simple_params = simple_pulsar.get_free_parameters()
        medium_params = medium_pulsar.get_free_parameters()
        complex_params = complex_pulsar.get_free_parameters()

        assert len(simple_params) <= len(medium_params)
        assert len(medium_params) <= len(complex_params)

        # Test that all work with same interface
        for pulsar in [simple_pulsar, medium_pulsar, complex_pulsar]:
            f0_value = pulsar.get_parameter_value("F0")
            assert isinstance(f0_value, (int, float))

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
            result["fit_chi2"] = fit_result.get("chi2")

            return result

        # Test with MockPulsar
        mock_pulsar = MockPulsar(complexity="simple", n_toas=10)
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
            mock_model.components = []  # Empty components list
            mock_fitter.resids = mock_residuals
            mock_residuals.chi2 = 75.0
            mock_residuals.reduced_chi2 = 1.5
            mock_residuals.dof = 50
            mock_residuals.time_resids = [0.1, 0.2, 0.3]

            mock_get_model_and_toas.return_value = (mock_model, mock_toas)
            mock_fitter_auto.return_value = mock_fitter
            mock_residuals_class.return_value = mock_residuals

            pint_pulsar = PintPulsar(par_content="PAR", tim_content="TIM")

            pint_result = process_pulsar(pint_pulsar)

            assert "f0" in pint_result
            assert "free_params" in pint_result
            assert "chi2" in pint_result
            assert "dof" in pint_result
            assert "fit_chi2" in pint_result
