"""
Performance tests comparing MockPulsar vs PintPulsar.

Tests the performance characteristics and trade-offs between different backends.
"""

import time
from unittest.mock import Mock, patch

import numpy as np

from pylk.core.models import MockPulsar, PintPulsar


class TestPulsarPerformanceComparison:
    """Test performance comparison between pulsar backends."""

    def test_creation_performance(self):
        """Test creation performance of different backends."""
        # Test MockPulsar creation performance
        mock_times = []
        for _ in range(5):
            start_time = time.time()
            MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=100)
            creation_time = time.time() - start_time
            mock_times.append(creation_time)

        mock_avg_time = np.mean(mock_times)
        mock_std_time = np.std(mock_times)

        # MockPulsar should be very fast
        assert mock_avg_time < 0.05  # < 50ms average
        assert mock_std_time < 0.01  # < 10ms standard deviation

        # Test PintPulsar creation performance (mocked)
        pint_times = []
        for _ in range(5):
            with patch("pint.models.get_model_and_toas") as mock_get_model_and_toas:
                mock_model = Mock()
                mock_toas = Mock()
                mock_get_model_and_toas.return_value = (mock_model, mock_toas)

                start_time = time.time()
                PintPulsar(par_content="PAR", tim_content="TIM")
                creation_time = time.time() - start_time
                pint_times.append(creation_time)

        pint_avg_time = np.mean(pint_times)
        pint_std_time = np.std(pint_times)

        # PintPulsar with mocks should also be fast
        assert pint_avg_time < 0.1  # < 100ms average
        assert pint_std_time < 0.02  # < 20ms standard deviation

    def test_fitting_performance(self):
        """Test fitting performance of different backends."""
        # Test MockPulsar fitting performance
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=100)

        mock_fit_times = []
        for _ in range(10):
            start_time = time.time()
            mock_pulsar.fit(params=["F0"])
            fit_time = time.time() - start_time
            mock_fit_times.append(fit_time)

        mock_avg_fit_time = np.mean(mock_fit_times)
        mock_std_fit_time = np.std(mock_fit_times)

        # MockPulsar fitting should be very fast
        assert mock_avg_fit_time < 0.01  # < 10ms average
        assert mock_std_fit_time < 0.005  # < 5ms standard deviation

        # Test PintPulsar fitting performance (mocked)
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

            pint_fit_times = []
            for _ in range(10):
                start_time = time.time()
                pint_pulsar.fit(params=["F0"])
                fit_time = time.time() - start_time
                pint_fit_times.append(fit_time)

            pint_avg_fit_time = np.mean(pint_fit_times)
            pint_std_fit_time = np.std(pint_fit_times)

            # PintPulsar with mocks should also be fast
            assert pint_avg_fit_time < 0.05  # < 50ms average
            assert pint_std_fit_time < 0.01  # < 10ms standard deviation

    def test_memory_usage_performance(self):
        """Test memory usage performance of different backends."""
        # Test MockPulsar memory usage
        mock_pulsars = []
        for i in range(20):
            pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=50)
            mock_pulsars.append(pulsar)

        # All should be created successfully
        assert len(mock_pulsars) == 20
        assert all(isinstance(p, MockPulsar) for p in mock_pulsars)

        # Test that they can be used independently
        for i, pulsar in enumerate(mock_pulsars):
            pulsar.set_parameter_value("F0", 100.0 + i)
            assert pulsar.get_parameter_value("F0") == 100.0 + i

        # Test PintPulsar memory usage (mocked)
        pint_pulsars = []
        for i in range(20):
            with patch("pint.models.get_model_and_toas") as mock_get_model_and_toas:
                mock_model = Mock()
                mock_toas = Mock()
                mock_fitter = Mock()
                mock_residuals = Mock()

                mock_model.F0.value = 100.0 + i
                mock_model.free_params = ["F0"]
                mock_fitter.resids = mock_residuals
                mock_residuals.chi2 = 100.0
                mock_residuals.reduced_chi2 = 2.0
                mock_residuals.dof = 50

                mock_get_model_and_toas.return_value = (mock_model, mock_toas)

                pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
                pulsar._fitter = mock_fitter
                pint_pulsars.append(pulsar)

        # All should be created successfully
        assert len(pint_pulsars) == 20
        assert all(isinstance(p, PintPulsar) for p in pint_pulsars)

    def test_scalability_performance(self):
        """Test scalability performance with different data sizes."""
        # Test MockPulsar scalability
        sizes = [10, 50, 100, 200]
        mock_times = []

        for size in sizes:
            start_time = time.time()
            pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=size)
            pulsar.fit()
            total_time = time.time() - start_time
            mock_times.append(total_time)

        # MockPulsar should scale linearly
        for i in range(1, len(sizes)):
            time_ratio = mock_times[i] / mock_times[i - 1]
            size_ratio = sizes[i] / sizes[i - 1]
            # Time should scale roughly linearly with size
            assert time_ratio < size_ratio * 2  # Allow some overhead

        # Test PintPulsar scalability (mocked)
        pint_times = []

        for size in sizes:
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
                mock_residuals.dof = size - 1

                mock_get_model_and_toas.return_value = (mock_model, mock_toas)
                mock_fitter_auto.return_value = mock_fitter

                start_time = time.time()
                pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
                pulsar.fit()
                total_time = time.time() - start_time
                pint_times.append(total_time)

        # PintPulsar with mocks should also scale reasonably
        for i in range(1, len(sizes)):
            time_ratio = pint_times[i] / pint_times[i - 1]
            size_ratio = sizes[i] / sizes[i - 1]
            # Time should scale roughly linearly with size
            assert time_ratio < size_ratio * 3  # Allow more overhead for mocked PINT

    def test_complexity_performance(self):
        """Test performance with different complexity levels."""
        # Test MockPulsar complexity performance
        complexities = ["simple", "medium", "complex"]
        mock_times = []

        for complexity in complexities:
            start_time = time.time()
            pulsar = MockPulsar("mock.par", "mock.tim", complexity=complexity, n_toas=100)
            pulsar.fit()
            total_time = time.time() - start_time
            mock_times.append(total_time)

        # More complex models should take slightly longer (allow for timing variations)
        assert mock_times[0] <= mock_times[1] * 1.5  # simple <= medium * 1.5
        assert mock_times[1] <= mock_times[2] * 1.5  # medium <= complex * 1.5

        # But all should still be fast
        for time_taken in mock_times:
            assert time_taken < 0.1  # < 100ms

    def test_parameter_access_performance(self):
        """Test parameter access performance."""
        # Test MockPulsar parameter access
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=100)

        start_time = time.time()
        for _ in range(1000):
            f0_value = mock_pulsar.get_parameter_value("F0")
            mock_pulsar.set_parameter_value("F0", f0_value + 0.001)
        mock_access_time = time.time() - start_time

        # MockPulsar parameter access should be very fast
        assert mock_access_time < 0.1  # < 100ms for 1000 operations

        # Test PintPulsar parameter access (mocked)
        with patch("pint.models.get_model_and_toas") as mock_get_model_and_toas:
            mock_model = Mock()
            mock_toas = Mock()
            mock_model.F0.value = 100.0
            mock_get_model_and_toas.return_value = (mock_model, mock_toas)

            pint_pulsar = PintPulsar(par_content="PAR", tim_content="TIM")

            start_time = time.time()
            for _ in range(1000):
                f0_value = pint_pulsar.get_parameter_value("F0")
                pint_pulsar.set_parameter_value("F0", f0_value + 0.001)
            pint_access_time = time.time() - start_time

            # PintPulsar parameter access should also be fast
            assert pint_access_time < 0.2  # < 200ms for 1000 operations

    def test_residuals_calculation_performance(self):
        """Test residuals calculation performance."""
        # Test MockPulsar residuals calculation
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=100)

        start_time = time.time()
        for _ in range(100):
            mock_pulsar.get_residuals_data()
        mock_residuals_time = time.time() - start_time

        # MockPulsar residuals calculation should be very fast
        assert mock_residuals_time < 0.05  # < 50ms for 100 operations

        # Test PintPulsar residuals calculation (mocked)
        with patch("pint.models.get_model_and_toas") as mock_get_model_and_toas:
            mock_model = Mock()
            mock_toas = Mock()
            mock_fitter = Mock()
            mock_residuals = Mock()

            mock_model.free_params = ["F0"]
            mock_fitter.resids = mock_residuals
            mock_residuals.chi2 = 100.0
            mock_residuals.reduced_chi2 = 2.0
            mock_residuals.dof = 50
            mock_residuals.time_resids = [0.1, 0.2, 0.3]

            mock_get_model_and_toas.return_value = (mock_model, mock_toas)

            pint_pulsar = PintPulsar(par_content="PAR", tim_content="TIM")
            pint_pulsar._fitter = mock_fitter

            start_time = time.time()
            for _ in range(100):
                pint_pulsar.get_residuals_data()
            pint_residuals_time = time.time() - start_time

            # PintPulsar residuals calculation should also be fast
            assert pint_residuals_time < 0.1  # < 100ms for 100 operations

    def test_backend_switching_performance(self):
        """Test performance of switching between backends."""
        # Test switching from MockPulsar to PintPulsar
        mock_pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=100)
        mock_result = mock_pulsar.fit()

        # Switch to PintPulsar (mocked)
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
            pint_result = pint_pulsar.fit()
            switch_time = time.time() - start_time

            # Backend switching should be reasonably fast
            assert switch_time < 0.2  # < 200ms

            # Both results should have same structure
            assert "chi2" in mock_result
            assert "chi2" in pint_result
            assert "reduced_chi2" in mock_result
            assert "reduced_chi2" in pint_result

    def test_concurrent_usage_performance(self):
        """Test performance with concurrent usage patterns."""
        # Test MockPulsar concurrent usage
        mock_pulsars = []
        for i in range(10):
            pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=50)
            mock_pulsars.append(pulsar)

        start_time = time.time()
        for pulsar in mock_pulsars:
            pulsar.fit()
            pulsar.get_residuals_data()
        mock_concurrent_time = time.time() - start_time

        # MockPulsar concurrent usage should be fast
        assert mock_concurrent_time < 0.1  # < 100ms for 10 pulsars

        # Test that MockPulsar can handle concurrent usage efficiently
        # (PintPulsar concurrent usage is tested in unit tests)
        assert len(mock_pulsars) == 10
        assert all(isinstance(p, MockPulsar) for p in mock_pulsars)
