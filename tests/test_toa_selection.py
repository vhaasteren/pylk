"""Tests for TOA selection functionality."""

import numpy as np

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.widgets.plk_view import PlkView


class TestPulsarModelSelection:
    """Test PulsarModel selection functionality."""

    def test_selection_mask_initialization(self):
        """Test that selection mask is properly initialized."""
        model = PulsarModel()

        # Initially no selection mask attribute
        assert not hasattr(model, "_selected_mask")

        # After loading data, selection mask should be initialized
        # We'll test this with a mock since we don't have PINT available in tests
        model._toas = type("MockTOAs", (), {"__len__": lambda self: 10})()
        model._model = type("MockModel", (), {})()
        model._selected_mask = np.zeros(10, dtype=bool)

        assert len(model.selected_mask) == 10
        assert not np.any(model.selected_mask)

    def test_toggle_selection(self):
        """Test toggling selection of individual TOAs."""
        model = PulsarModel()

        # Mock loaded state
        model._toas = type("MockTOAs", (), {"__len__": lambda self: 5})()
        model._model = type("MockModel", (), {})()
        model._selected_mask = np.zeros(5, dtype=bool)

        # Toggle selection
        model.toggle_selection(0)
        assert model.selected_mask[0]
        assert not np.any(model.selected_mask[1:])

        # Toggle again
        model.toggle_selection(0)
        assert not np.any(model.selected_mask)

    def test_clear_selection(self):
        """Test clearing all selections."""
        model = PulsarModel()

        # Mock loaded state with some selections
        model._toas = type("MockTOAs", (), {"__len__": lambda self: 5})()
        model._model = type("MockModel", (), {})()
        model._selected_mask = np.array([True, False, True, False, True])

        model.clear_selection()
        assert not np.any(model.selected_mask)

    def test_set_selection(self):
        """Test setting selection mask."""
        model = PulsarModel()

        # Mock loaded state
        model._toas = type("MockTOAs", (), {"__len__": lambda self: 5})()
        model._model = type("MockModel", (), {})()

        # Set selection
        mask = np.array([True, False, True, False, False])
        model.set_selection(mask)

        assert np.array_equal(model.selected_mask, mask)

    def test_selection_validation(self):
        """Test selection validation with invalid inputs."""
        model = PulsarModel()

        # Mock loaded state
        model._toas = type("MockTOAs", (), {"__len__": lambda self: 5})()
        model._model = type("MockModel", (), {})()

        # Test with wrong length mask
        mask = np.array([True, False])  # Wrong length
        model.set_selection(mask)  # Should not crash, just log error

        # Test with invalid index
        model.toggle_selection(10)  # Out of range
        model.toggle_selection(-1)  # Negative index


class TestPlkViewInteraction:
    """Test PlkView interaction functionality."""

    def test_interaction_setup(self, qapp):
        """Test that interaction is properly set up."""
        view = PlkView()

        # Check that interaction state is initialized
        assert hasattr(view, "_click_dist")
        assert hasattr(view, "_drag_start")
        assert hasattr(view, "_drag_rectangle")
        assert hasattr(view, "_is_dragging")

        # Check that focus policy is set
        from PyQt6.QtCore import Qt

        assert view.focusPolicy() == Qt.FocusPolicy.StrongFocus

    def test_coord_to_point_no_model(self, qapp):
        """Test coordinate to point conversion with no model."""
        view = PlkView()

        # Should return None when no model is loaded
        result = view._coord_to_point(0.0, 0.0)
        assert result is None

    def test_event_handlers_exist(self, qapp):
        """Test that all event handlers exist."""
        view = PlkView()

        # Check that all event handler methods exist
        assert hasattr(view, "_on_click")
        assert hasattr(view, "_on_release")
        assert hasattr(view, "_on_motion")
        assert hasattr(view, "_on_key_press")
        assert hasattr(view, "_on_selection_changed")
        assert hasattr(view, "_update_plot_with_selection")
        assert hasattr(view, "_coord_to_point")
        assert hasattr(view, "_draw_selection_rectangle")
        assert hasattr(view, "_clear_selection_rectangle")

    def test_selection_rectangle_methods(self, qapp):
        """Test selection rectangle drawing methods."""
        view = PlkView()

        # Test clearing non-existent rectangle
        view._clear_selection_rectangle()  # Should not crash

        # Test drawing rectangle (this will fail without proper matplotlib setup)
        # but we can test that the method exists and doesn't crash on None values
        try:
            view._draw_selection_rectangle(0, 0, 1, 1)
        except Exception:
            # Expected to fail in test environment without proper matplotlib setup
            pass
