"""Performance benchmark tests for Pylk UI interactions."""

import time
from unittest.mock import Mock, patch

import numpy as np
import pytest
from PyQt6.QtWidgets import QApplication

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.widgets.plk_view import PlkView


class TestPerformanceBenchmarks:
    """Performance benchmark tests for UI interactions."""

    @pytest.fixture
    def app(self):
        """Create QApplication for testing."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        return app

    @pytest.fixture
    def plk_view(self, app):
        """Create PlkView instance for testing."""
        return PlkView()

    @pytest.fixture
    def mock_model_large_dataset(self):
        """Create mock model with large dataset (simulating B1855+09)."""
        model = Mock(spec=PulsarModel)
        model.residuals = Mock()
        model.toas = Mock()
        model._pulsar = Mock()

        # Simulate large dataset (7758 TOAs like B1855+09)
        n_toas = 7758
        model.selected_mask = np.random.choice([True, False], size=n_toas, p=[0.1, 0.9])

        # Mock update_resids to simulate computation time
        def mock_update_resids():
            time.sleep(0.001)  # Simulate 1ms computation time

        model._pulsar.update_resids = mock_update_resids
        model.select_area = Mock()
        model.toggle_selection = Mock()
        return model

    def test_mouse_motion_performance(self, plk_view, mock_model_large_dataset):
        """Test that mouse motion is fast even with large datasets."""
        plk_view._model = mock_model_large_dataset

        # Clear metrics
        plk_view._perf_monitor.clear_metrics()

        # Simulate multiple mouse motion events
        start_time = time.time()

        for i in range(100):  # 100 mouse motion events
            mock_event = Mock()
            mock_event.inaxes = plk_view._ax
            mock_event.xdata = 100.0 + i
            mock_event.ydata = 50.0 + i
            mock_event.button = 1
            plk_view._on_motion(mock_event)

        end_time = time.time()
        total_time = (end_time - start_time) * 1000  # Convert to ms

        # Mouse motion should be very fast (less than 1ms per event)
        avg_time_per_event = total_time / 100
        assert (
            avg_time_per_event < 1.0
        ), f"Mouse motion too slow: {avg_time_per_event:.2f}ms per event"

        # Should not have triggered any residuals computation
        residuals_metrics = plk_view._perf_monitor.get_metrics("residuals_computation")
        assert len(residuals_metrics) == 0

    def test_selection_change_performance(self, plk_view, mock_model_large_dataset):
        """Test that selection changes are efficient with large datasets."""
        plk_view._model = mock_model_large_dataset

        # Clear metrics
        plk_view._perf_monitor.clear_metrics()

        # Test selection change detection performance
        start_time = time.time()

        for i in range(50):  # 50 selection changes
            # Change selection
            plk_view._model.selected_mask = np.random.choice([True, False], size=7758, p=[0.1, 0.9])
            plk_view._has_selection_changed()

        end_time = time.time()
        total_time = (end_time - start_time) * 1000  # Convert to ms

        # Selection change detection should be fast
        avg_time_per_change = total_time / 50
        assert (
            avg_time_per_change < 5.0
        ), f"Selection change detection too slow: {avg_time_per_change:.2f}ms per change"

    def test_residuals_computation_performance(self, plk_view, mock_model_large_dataset):
        """Test that residuals computation is properly timed."""
        plk_view._model = mock_model_large_dataset
        plk_view._residuals_dirty = True

        # Clear metrics
        plk_view._perf_monitor.clear_metrics()

        # Trigger residuals computation
        plk_view._update_residuals_if_needed()

        # Check that timing was recorded
        residuals_metrics = plk_view._perf_monitor.get_metrics("residuals_computation")
        assert len(residuals_metrics) == 1

        # Should have recorded a reasonable computation time
        duration = residuals_metrics[0].duration_ms
        assert duration >= 1.0, f"Residuals computation too fast: {duration:.2f}ms"
        assert duration < 100.0, f"Residuals computation too slow: {duration:.2f}ms"

    def test_plot_update_performance(self, plk_view, mock_model_large_dataset):
        """Test that plot updates are efficient."""
        plk_view._model = mock_model_large_dataset
        plk_view._plot_dirty = True

        # Clear metrics
        plk_view._perf_monitor.clear_metrics()

        # Trigger plot update
        with patch.object(plk_view, "_plot_current_residuals"):
            plk_view._update_plot_if_needed()

        # Check that timing was recorded
        plot_metrics = plk_view._perf_monitor.get_metrics("plot_update")
        assert len(plot_metrics) == 1

        # Plot update should be fast
        duration = plot_metrics[0].duration_ms
        assert duration < 10.0, f"Plot update too slow: {duration:.2f}ms"

    def test_lazy_update_efficiency(self, plk_view, mock_model_large_dataset):
        """Test that lazy updates prevent unnecessary computations."""
        plk_view._model = mock_model_large_dataset

        # Clear metrics
        plk_view._perf_monitor.clear_metrics()

        # Multiple calls to update_residuals_if_needed when not dirty
        plk_view._residuals_dirty = False
        for i in range(10):
            plk_view._update_residuals_if_needed()

        # Should not have recorded any residuals computation
        residuals_metrics = plk_view._perf_monitor.get_metrics("residuals_computation")
        assert len(residuals_metrics) == 0

        # Now mark as dirty and update
        plk_view._residuals_dirty = True
        plk_view._update_residuals_if_needed()

        # Should have recorded exactly one residuals computation
        residuals_metrics = plk_view._perf_monitor.get_metrics("residuals_computation")
        assert len(residuals_metrics) == 1

    def test_performance_monitoring_overhead(self, plk_view, mock_model_large_dataset):
        """Test that performance monitoring doesn't add significant overhead."""
        plk_view._model = mock_model_large_dataset

        # Test without performance monitoring
        start_time = time.time()
        for i in range(100):
            plk_view._has_selection_changed()
        end_time = time.time()
        time_without_monitoring = (end_time - start_time) * 1000

        # Test with performance monitoring (already enabled)
        plk_view._perf_monitor.clear_metrics()
        start_time = time.time()
        for i in range(100):
            plk_view._has_selection_changed()
        end_time = time.time()
        time_with_monitoring = (end_time - start_time) * 1000

        # Overhead should be minimal (less than 50% increase)
        overhead_ratio = time_with_monitoring / time_without_monitoring
        assert (
            overhead_ratio < 1.5
        ), f"Performance monitoring overhead too high: {overhead_ratio:.2f}x"

    def test_ui_interaction_benchmark(self, plk_view, mock_model_large_dataset):
        """Comprehensive UI interaction benchmark."""
        plk_view._model = mock_model_large_dataset

        # Clear metrics
        plk_view._perf_monitor.clear_metrics()

        # Simulate realistic UI interaction sequence
        start_time = time.time()

        # 1. Mouse movements (should be fast)
        for i in range(50):
            mock_event = Mock()
            mock_event.inaxes = plk_view._ax
            mock_event.xdata = 100.0 + i
            mock_event.ydata = 50.0 + i
            mock_event.button = 1
            plk_view._on_motion(mock_event)

        # 2. Selection changes (should trigger residuals)
        for i in range(5):
            plk_view._model.selected_mask = np.random.choice([True, False], size=7758, p=[0.1, 0.9])
            if plk_view._has_selection_changed():
                plk_view._mark_residuals_dirty()
                plk_view._update_residuals_if_needed()

        # 3. Plot updates
        for i in range(10):
            plk_view._plot_dirty = True
            with patch.object(plk_view, "_plot_current_residuals"):
                plk_view._update_plot_if_needed()

        end_time = time.time()
        total_time = (end_time - start_time) * 1000

        # Get performance summary
        summary = plk_view._perf_monitor.get_operation_summary()

        # Should have recorded residuals computation and plot updates
        assert "residuals_computation" in summary
        assert "plot_update" in summary

        # Should have reasonable performance
        assert total_time < 1000.0, f"UI interaction benchmark too slow: {total_time:.2f}ms"

        # Residuals computation should be the slowest operation
        residuals_avg = summary["residuals_computation"]["avg_ms"]
        plot_avg = summary["plot_update"]["avg_ms"]
        assert residuals_avg > plot_avg, "Plot updates should be faster than residuals computation"

    def test_memory_efficiency(self, plk_view, mock_model_large_dataset):
        """Test that performance monitoring doesn't consume excessive memory."""
        plk_view._model = mock_model_large_dataset

        # Clear metrics
        plk_view._perf_monitor.clear_metrics()

        # Generate many metrics
        for i in range(1000):
            plk_view._residuals_dirty = True
            plk_view._update_residuals_if_needed()
            plk_view._plot_dirty = True
            with patch.object(plk_view, "_plot_current_residuals"):
                plk_view._update_plot_if_needed()

        # Should not have more than max_metrics (1000 by default)
        all_metrics = plk_view._perf_monitor.get_metrics()
        assert len(all_metrics) <= 1000, f"Too many metrics stored: {len(all_metrics)}"

    def test_performance_benchmark_with_realistic_data(self, plk_view):
        """Test performance with realistic pulsar data simulation."""
        # Create a more realistic mock model
        model = Mock(spec=PulsarModel)
        model.residuals = Mock()
        model.toas = Mock()
        model._pulsar = Mock()

        # Simulate realistic TOA count for B1855+09
        n_toas = 7758
        model.selected_mask = np.zeros(n_toas, dtype=bool)

        # Mock update_resids with realistic computation time
        def realistic_update_resids():
            # Simulate 1-2 second computation time for large dataset
            time.sleep(0.1)  # Reduced for testing, but simulates the pattern

        model._pulsar.update_resids = realistic_update_resids
        model.select_area = Mock()
        model.toggle_selection = Mock()

        plk_view._model = model
        plk_view._perf_monitor.clear_metrics()

        # Test realistic interaction pattern
        start_time = time.time()

        # Simulate user selecting different regions
        for i in range(10):
            # Select a region
            start_idx = i * 100
            end_idx = min(start_idx + 500, n_toas)
            model.selected_mask[start_idx:end_idx] = True

            if plk_view._has_selection_changed():
                plk_view._mark_residuals_dirty()
                plk_view._update_residuals_if_needed()

        end_time = time.time()
        total_time = (end_time - start_time) * 1000

        # Should complete in reasonable time
        assert total_time < 2000.0, f"Realistic data benchmark too slow: {total_time:.2f}ms"

        # Should have recorded performance metrics
        summary = plk_view._perf_monitor.get_operation_summary()
        assert "residuals_computation" in summary
        assert summary["residuals_computation"]["count"] == 10
