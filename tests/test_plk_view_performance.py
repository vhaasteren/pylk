"""Unit tests for PlkView performance optimizations."""

from unittest.mock import Mock, patch

import pytest
from PyQt6.QtWidgets import QApplication

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.widgets.plk_view import PlkView


class TestPlkViewPerformance:
    """Test performance optimizations in PlkView."""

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
    def mock_model(self):
        """Create mock PulsarModel for testing."""
        model = Mock(spec=PulsarModel)
        model.residuals = Mock()
        model.toas = Mock()
        model._pulsar = Mock()
        model._pulsar.update_resids = Mock()
        return model

    def test_dirty_flags_initialization(self, plk_view):
        """Test that dirty flags are properly initialized."""
        assert plk_view._residuals_dirty is True
        assert plk_view._plot_dirty is True
        assert plk_view._selection_dirty is True

    def test_mark_residuals_dirty(self, plk_view):
        """Test marking residuals as dirty."""
        plk_view._residuals_dirty = False
        plk_view._mark_residuals_dirty()
        assert plk_view._residuals_dirty is True

    def test_mark_plot_dirty(self, plk_view):
        """Test marking plot as dirty."""
        plk_view._plot_dirty = False
        plk_view._mark_plot_dirty()
        assert plk_view._plot_dirty is True

    def test_update_residuals_if_needed_when_dirty(self, plk_view, mock_model):
        """Test that residuals are updated when dirty flag is set."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = True

        plk_view._update_residuals_if_needed()

        # Should call update_resids on the pulsar
        mock_model._pulsar.update_resids.assert_called_once()
        assert plk_view._residuals_dirty is False

    def test_update_residuals_if_needed_when_clean(self, plk_view, mock_model):
        """Test that residuals are not updated when dirty flag is not set."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = False

        plk_view._update_residuals_if_needed()

        # Should not call update_resids
        mock_model._pulsar.update_resids.assert_not_called()

    def test_update_residuals_if_needed_no_model(self, plk_view):
        """Test that residuals update is skipped when no model is set."""
        plk_view._model = None
        plk_view._residuals_dirty = True

        plk_view._update_residuals_if_needed()

        # Should not raise an error and should not update residuals
        assert plk_view._residuals_dirty is True

    def test_update_plot_if_needed_when_dirty(self, plk_view, mock_model):
        """Test that plot is updated when dirty flag is set."""
        plk_view._model = mock_model
        plk_view._plot_dirty = True
        plk_view._residuals_dirty = True

        with patch.object(plk_view, "_plot_current_residuals") as mock_plot:
            plk_view._update_plot_if_needed()

            # Should call update_residuals_if_needed first
            mock_model._pulsar.update_resids.assert_called_once()
            # Should call plot method
            mock_plot.assert_called_once()
            assert plk_view._plot_dirty is False

    def test_update_plot_if_needed_when_clean(self, plk_view, mock_model):
        """Test that plot is not updated when dirty flag is not set."""
        plk_view._model = mock_model
        plk_view._plot_dirty = False

        with patch.object(plk_view, "_plot_current_residuals") as mock_plot:
            plk_view._update_plot_if_needed()

            # Should not call plot method
            mock_plot.assert_not_called()

    def test_set_model_resets_dirty_flags(self, plk_view, mock_model):
        """Test that setting a new model resets dirty flags."""
        plk_view._residuals_dirty = False
        plk_view._plot_dirty = False
        plk_view._selection_dirty = False

        plk_view.set_model(mock_model)

        assert plk_view._residuals_dirty is True
        assert plk_view._plot_dirty is True
        assert plk_view._selection_dirty is True

    def test_selection_change_marks_residuals_dirty(self, plk_view, mock_model):
        """Test that selection changes mark residuals as dirty."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = False

        # Simulate selection change
        plk_view._mark_residuals_dirty()

        assert plk_view._residuals_dirty is True

    def test_lazy_update_pattern_efficiency(self, plk_view, mock_model):
        """Test that lazy update pattern prevents unnecessary computations."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = True
        plk_view._plot_dirty = True

        # First update should trigger computation
        plk_view._update_plot_if_needed()
        assert mock_model._pulsar.update_resids.call_count == 1
        assert plk_view._residuals_dirty is False
        assert plk_view._plot_dirty is False

        # Second update should not trigger computation
        plk_view._update_plot_if_needed()
        assert mock_model._pulsar.update_resids.call_count == 1  # Still 1

    def test_model_without_update_resids_method(self, plk_view):
        """Test handling of model without update_resids method."""
        mock_model = Mock(spec=PulsarModel)
        mock_model._pulsar = Mock()
        # Remove update_resids method
        del mock_model._pulsar.update_resids
        mock_model.update_residuals = Mock()

        plk_view._model = mock_model
        plk_view._residuals_dirty = True

        plk_view._update_residuals_if_needed()

        # Should call update_residuals on model
        mock_model.update_residuals.assert_called_once()
        assert plk_view._residuals_dirty is False

    def test_performance_optimization_prevents_redundant_updates(self, plk_view, mock_model):
        """Test that performance optimization prevents redundant updates."""
        plk_view._model = mock_model
        plk_view._residuals_dirty = True

        # Multiple calls to update_residuals_if_needed should only update once
        plk_view._update_residuals_if_needed()
        plk_view._update_residuals_if_needed()
        plk_view._update_residuals_if_needed()

        # Should only call update_resids once
        assert mock_model._pulsar.update_resids.call_count == 1
        assert plk_view._residuals_dirty is False
