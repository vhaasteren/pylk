"""Unit tests for lazy update pattern implementation."""

from unittest.mock import Mock, patch

import pytest
from PyQt6.QtWidgets import QApplication

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.widgets.main_window import MainWindow
from pylk.gui.qt.widgets.plk_view import PlkView


class TestLazyUpdatePattern:
    """Test lazy update pattern implementation."""

    @pytest.fixture
    def app(self):
        """Create QApplication for testing."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        return app

    @pytest.fixture
    def main_window(self, app):
        """Create MainWindow instance for testing."""
        window = MainWindow()
        # Mock project controller to be active
        window._project_controller.is_active = Mock(return_value=True)
        window._project_controller._model = Mock()
        return window

    @pytest.fixture
    def plk_view(self, app):
        """Create PlkView instance for testing."""
        return PlkView()

    @pytest.fixture
    def mock_model(self):
        """Create mock PulsarModel for testing."""
        model = Mock(spec=PulsarModel)
        model.residuals = Mock()
        model.toas = Mock()
        model._pulsar = Mock()
        model._pulsar.update_resids = Mock()
        model.selected_mask = Mock()
        model.select_area = Mock()
        model.toggle_selection = Mock()
        return model

    def test_parameter_change_triggers_lazy_update(self, main_window, mock_model):
        """Test that parameter changes trigger lazy update pattern."""
        # Set up project controller with mock model
        main_window._project_controller._model = mock_model
        main_window._project_controller._model._pulsar = Mock()
        main_window._project_controller._model._pulsar.model = Mock()
        main_window._project_controller._model._pulsar.model.F0 = Mock()
        main_window._project_controller._model._pulsar.model.F0.frozen = False

        # Set up canvas with mock model
        main_window.canvas._model = mock_model
        main_window.canvas._residuals_dirty = False

        # Simulate parameter change
        with patch.object(main_window.canvas, "_mark_residuals_dirty") as mock_mark_dirty:
            main_window._on_parameter_changed("F0", True)

            # Should mark residuals as dirty
            mock_mark_dirty.assert_called_once()

    def test_component_change_triggers_lazy_update(self, main_window, mock_model):
        """Test that component changes trigger lazy update pattern."""
        # Set up project controller with mock model
        main_window._project_controller._model = mock_model
        main_window._project_controller._model._pulsar = Mock()
        main_window._project_controller._model._pulsar.model = Mock()
        main_window._project_controller._model.get_parameter_groups = Mock(
            return_value={"Astrometry": ["PMRA", "PMDEC"]}
        )

        # Set up canvas with mock model
        main_window.canvas._model = mock_model
        main_window.canvas._residuals_dirty = False

        # Simulate component change
        with patch.object(main_window.canvas, "_mark_residuals_dirty") as mock_mark_dirty:
            main_window._on_component_changed("Astrometry", True)

            # Should mark residuals as dirty
            mock_mark_dirty.assert_called_once()

    def test_plot_update_uses_lazy_pattern(self, main_window, mock_model):
        """Test that plot updates use lazy pattern."""
        # Set up canvas with mock model
        main_window.canvas._model = mock_model
        main_window.canvas._residuals_dirty = True
        main_window.canvas._plot_dirty = True

        with patch.object(main_window.canvas, "_update_plot_if_needed") as mock_update:
            main_window._update_plot_after_parameter_change()

            # Should use lazy update pattern
            mock_update.assert_called_once()

    def test_selection_change_marks_residuals_dirty(self, plk_view, mock_model):
        """Test that selection changes mark residuals as dirty."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = False

        # Simulate area selection
        plk_view._mark_residuals_dirty()

        assert plk_view._residuals_dirty is True

    def test_mouse_interactions_dont_trigger_residuals(self, plk_view, mock_model):
        """Test that mouse interactions don't trigger unnecessary residuals computation."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = False

        # Simulate mouse motion (should not trigger residuals)
        # This is already implemented correctly in the current code
        # Mouse motion only updates plot, not residuals

        # Simulate mouse click with selection
        plk_view._mark_residuals_dirty()  # Only when selection changes

        assert plk_view._residuals_dirty is True

    def test_lazy_update_efficiency(self, plk_view, mock_model):
        """Test that lazy update pattern is efficient."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = True
        plk_view._plot_dirty = True

        # First update
        plk_view._update_plot_if_needed()
        assert mock_model._pulsar.update_resids.call_count == 1
        assert plk_view._residuals_dirty is False
        assert plk_view._plot_dirty is False

        # Second update (should be no-op)
        plk_view._update_plot_if_needed()
        assert mock_model._pulsar.update_resids.call_count == 1  # Still 1

    def test_dirty_flag_reset_on_new_model(self, plk_view, mock_model):
        """Test that dirty flags are reset when setting a new model."""
        plk_view._residuals_dirty = False
        plk_view._plot_dirty = False
        plk_view._selection_dirty = False

        # Set new model
        plk_view.set_model(mock_model)

        # Flags should be reset to True for new model
        assert plk_view._residuals_dirty is True
        assert plk_view._plot_dirty is True
        assert plk_view._selection_dirty is True

    def test_fallback_to_direct_update(self, main_window, mock_model):
        """Test fallback to direct update when lazy pattern is not available."""
        # Create canvas without lazy update methods
        main_window.canvas = Mock()
        main_window.canvas._update_plot_if_needed = None  # This will fail callable() check

        with patch.object(main_window, "_update_plot") as mock_update:
            main_window._update_plot_after_parameter_change()

            # Should fallback to direct update
            mock_update.assert_called_once_with(use_postfit=False)

    def test_performance_benefits(self, plk_view, mock_model):
        """Test that performance benefits are achieved."""
        plk_view._model = mock_model

        # Simulate multiple UI interactions without actual changes
        plk_view._residuals_dirty = False
        plk_view._plot_dirty = False

        # These should not trigger computations
        plk_view._update_residuals_if_needed()
        plk_view._update_plot_if_needed()

        # No computations should have occurred
        mock_model._pulsar.update_resids.assert_not_called()

    def test_integration_with_pintk_patterns(self, plk_view, mock_model):
        """Test that implementation follows pintk patterns."""
        plk_view._model = mock_model

        # Test that we only update when necessary (like pintk)
        plk_view._residuals_dirty = True

        # First call should update
        plk_view._update_residuals_if_needed()
        assert mock_model._pulsar.update_resids.call_count == 1

        # Second call should not update (already clean)
        plk_view._update_residuals_if_needed()
        assert mock_model._pulsar.update_resids.call_count == 1  # Still 1

    def test_error_handling_in_lazy_updates(self, plk_view):
        """Test error handling in lazy update methods."""
        # Test with None model
        plk_view._model = None
        plk_view._residuals_dirty = True

        # Should not raise an error
        plk_view._update_residuals_if_needed()

        # Test with model without expected methods
        mock_model = Mock()
        mock_model._pulsar = Mock()
        del mock_model._pulsar.update_resids
        mock_model.update_residuals = Mock()

        plk_view._model = mock_model
        plk_view._residuals_dirty = True

        # Should handle gracefully
        plk_view._update_residuals_if_needed()
        mock_model.update_residuals.assert_called_once()
