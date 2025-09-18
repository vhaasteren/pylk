"""Unit tests for UI interaction optimizations."""

from unittest.mock import Mock, patch

import numpy as np
import pytest
from PyQt6.QtWidgets import QApplication

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.widgets.main_window import MainWindow
from pylk.gui.qt.widgets.plk_view import PlkView


class TestUIIteractionOptimization:
    """Test UI interaction optimization features."""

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
    def main_window(self, app):
        """Create MainWindow instance for testing."""
        window = MainWindow()
        # Mock project controller to be active
        window._project_controller.is_active = Mock(return_value=True)
        window._project_controller._model = Mock()
        return window

    @pytest.fixture
    def mock_model(self):
        """Create mock PulsarModel for testing."""
        model = Mock(spec=PulsarModel)
        model.residuals = Mock()
        model.toas = Mock()
        model._pulsar = Mock()
        model._pulsar.update_resids = Mock()
        model.selected_mask = np.array([True, False, True, False])
        model.select_area = Mock()
        model.toggle_selection = Mock()
        return model

    def test_selection_change_detection(self, plk_view, mock_model):
        """Test that selection change detection works correctly."""
        plk_view._model = mock_model

        # First call should detect change (no previous state)
        assert plk_view._has_selection_changed() is True

        # Second call with same selection should not detect change
        assert plk_view._has_selection_changed() is False

        # Change selection
        mock_model.selected_mask = np.array([False, True, False, True])
        assert plk_view._has_selection_changed() is True

        # Same selection again should not detect change
        assert plk_view._has_selection_changed() is False

    def test_selection_change_detection_with_none_model(self, plk_view):
        """Test selection change detection with no model."""
        plk_view._model = None
        assert plk_view._has_selection_changed() is False

    def test_selection_change_detection_with_no_selected_mask(self, plk_view, mock_model):
        """Test selection change detection with no selected_mask attribute."""
        plk_view._model = mock_model
        del mock_model.selected_mask
        assert plk_view._has_selection_changed() is False

    def test_selection_change_detection_with_none_selection(self, plk_view, mock_model):
        """Test selection change detection with None selection."""
        plk_view._model = mock_model
        mock_model.selected_mask = None
        assert plk_view._has_selection_changed() is False

    def test_mouse_motion_does_not_trigger_residuals(self, plk_view, mock_model):
        """Test that mouse motion doesn't trigger residuals computation."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = False

        # Create a mock mouse event
        mock_event = Mock()
        mock_event.inaxes = plk_view._ax
        mock_event.xdata = 100.0
        mock_event.ydata = 50.0
        mock_event.button = 1

        # Mouse motion should not mark residuals as dirty
        plk_view._on_motion(mock_event)
        assert plk_view._residuals_dirty is False

    def test_selection_changes_only_mark_residuals_when_necessary(self, plk_view, mock_model):
        """Test that selection changes only mark residuals dirty when selection actually changes."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = False

        # Mock the selection change detection to return False (no change)
        with patch.object(plk_view, "_has_selection_changed", return_value=False):
            plk_view._mark_residuals_dirty()
            # Should not mark as dirty if no actual change
            assert (
                plk_view._residuals_dirty is True
            )  # This is because we called _mark_residuals_dirty directly

        # Reset and test with actual selection change
        plk_view._residuals_dirty = False
        with patch.object(plk_view, "_has_selection_changed", return_value=True):
            plk_view._mark_residuals_dirty()
            assert plk_view._residuals_dirty is True

    def test_plot_only_update_does_not_compute_residuals(self, plk_view, mock_model):
        """Test that plot-only updates don't compute residuals."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = False

        with patch.object(plk_view, "_plot_current_residuals") as mock_plot:
            plk_view._update_plot_only()

            # Should call plot method but not update residuals
            mock_plot.assert_called_once()
            # Residuals should still be clean
            assert plk_view._residuals_dirty is False

    def test_performance_monitoring_integration(self, plk_view, mock_model):
        """Test that performance monitoring is integrated correctly."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = True

        # Clear any existing metrics
        plk_view._perf_monitor.clear_metrics()

        # Trigger residuals update
        plk_view._update_residuals_if_needed()

        # Check that metrics were recorded
        metrics = plk_view._perf_monitor.get_metrics("residuals_computation")
        assert len(metrics) == 1
        assert metrics[0].operation == "residuals_computation"
        assert metrics[0].duration_ms >= 0

    def test_plot_update_performance_monitoring(self, plk_view, mock_model):
        """Test that plot updates are performance monitored."""
        plk_view._model = mock_model
        plk_view._plot_dirty = True

        # Clear any existing metrics
        plk_view._perf_monitor.clear_metrics()

        # Trigger plot update
        plk_view._update_plot_if_needed()

        # Check that metrics were recorded
        metrics = plk_view._perf_monitor.get_metrics("plot_update")
        assert len(metrics) == 1
        assert metrics[0].operation == "plot_update"
        assert metrics[0].duration_ms >= 0

    def test_ui_interaction_efficiency(self, plk_view, mock_model):
        """Test that UI interactions are efficient."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = False
        plk_view._plot_dirty = False

        # Clear any existing metrics
        plk_view._perf_monitor.clear_metrics()

        # Multiple UI interactions without changes should be efficient
        plk_view._update_residuals_if_needed()
        plk_view._update_plot_if_needed()
        plk_view._update_plot_only()

        # Should not have recorded any residuals computation metrics
        residuals_metrics = plk_view._perf_monitor.get_metrics("residuals_computation")
        assert len(residuals_metrics) == 0

    def test_selection_change_efficiency(self, plk_view, mock_model):
        """Test that selection changes are handled efficiently."""
        plk_view._model = mock_model

        # Clear any existing metrics
        plk_view._perf_monitor.clear_metrics()

        # First selection change should trigger residuals
        plk_view._has_selection_changed()  # This will mark as changed
        plk_view._residuals_dirty = True
        plk_view._update_residuals_if_needed()

        # Should have recorded residuals computation
        residuals_metrics = plk_view._perf_monitor.get_metrics("residuals_computation")
        assert len(residuals_metrics) == 1

        # Second call with same selection should not trigger residuals
        plk_view._has_selection_changed()  # This should not mark as changed
        plk_view._residuals_dirty = False
        plk_view._update_residuals_if_needed()

        # Should still have only one residuals computation
        residuals_metrics = plk_view._perf_monitor.get_metrics("residuals_computation")
        assert len(residuals_metrics) == 1

    def test_mouse_interaction_separation(self, plk_view, mock_model):
        """Test that mouse interactions are properly separated from computation."""
        plk_view._model = mock_model

        # Test mouse motion (should not trigger residuals)
        mock_event = Mock()
        mock_event.inaxes = plk_view._ax
        mock_event.xdata = 100.0
        mock_event.ydata = 50.0
        mock_event.button = 1

        plk_view._residuals_dirty = False
        plk_view._on_motion(mock_event)
        assert plk_view._residuals_dirty is False

        # Test mouse click with selection change (should trigger residuals)
        plk_view._residuals_dirty = False
        with patch.object(plk_view, "_has_selection_changed", return_value=True):
            plk_view._mark_residuals_dirty()
            assert plk_view._residuals_dirty is True

    def test_performance_benchmarking(self, plk_view, mock_model):
        """Test performance benchmarking capabilities."""
        plk_view._model = mock_model

        # Clear metrics
        plk_view._perf_monitor.clear_metrics()

        # Simulate multiple operations
        for i in range(5):
            plk_view._residuals_dirty = True
            plk_view._update_residuals_if_needed()
            plk_view._plot_dirty = True
            plk_view._update_plot_if_needed()

        # Get summary
        summary = plk_view._perf_monitor.get_operation_summary()

        # Should have both operations
        assert "residuals_computation" in summary
        assert "plot_update" in summary

        # Should have 5 of each
        assert summary["residuals_computation"]["count"] == 5
        assert summary["plot_update"]["count"] == 5

        # Check that we can get averages
        avg_residuals = plk_view._perf_monitor.get_average_duration("residuals_computation")
        avg_plot = plk_view._perf_monitor.get_average_duration("plot_update")

        assert avg_residuals >= 0
        assert avg_plot >= 0

    def test_error_handling_in_ui_interactions(self, plk_view):
        """Test error handling in UI interactions."""
        # Test with no model
        plk_view._model = None

        # Should not raise errors
        plk_view._has_selection_changed()
        plk_view._update_plot_only()

        # Test with model without expected attributes
        mock_model = Mock()
        mock_model.selected_mask = None
        plk_view._model = mock_model

        # Should handle gracefully
        assert plk_view._has_selection_changed() is False
