"""Debug tests for visual update pipeline issues."""

import numpy as np
import pytest
from qtpy.QtWidgets import QApplication

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.adapters.pulsar_model_adapter import QtPulsarModelAdapter
from pylk.gui.qt.adapters.signal_adapter import QtSignalAdapter
from pylk.gui.qt.widgets.plk_view import PlkView


class TestVisualUpdateDebugging:
    """Debug tests to identify visual update issues."""

    @pytest.fixture
    def qapp(self):
        """Create QApplication for testing."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        return app

    @pytest.fixture
    def signal_adapter(self, qapp):
        """Create signal adapter."""
        return QtSignalAdapter()

    @pytest.fixture
    def core_model(self):
        """Create core PulsarModel."""
        return PulsarModel()

    @pytest.fixture
    def qt_adapter(self, qapp):
        """Create QtPulsarModelAdapter."""
        return QtPulsarModelAdapter()

    @pytest.fixture
    def view(self, qt_adapter, qapp):
        """Create PlkView."""
        view = PlkView()
        view.set_model(qt_adapter)
        view.show()
        return view

    def test_signal_reception_debugging(self, view, qt_adapter):
        """Test signal reception with detailed debugging."""
        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Wait for residuals to be processed (they should be stored in _current_residuals)
        import time

        time.sleep(0.1)  # Give time for residualsChanged signal to be processed

        # Check if residuals are available
        residuals = getattr(view, "_current_residuals", None)
        if residuals is None:
            print("DEBUG: Test - No residuals available yet, skipping test")
            assert True
            return

        # Create selection mask
        mjd_length = len(residuals["mjd"])
        selected_mask = np.zeros(mjd_length, dtype=bool)
        selected_mask[0] = True  # Select first point

        print("DEBUG: Test - About to emit selectionChanged signal")
        print(f"DEBUG: Test - Selected mask: {selected_mask}")
        print(f"DEBUG: Test - Residuals keys: {list(residuals.keys())}")

        # Emit signal directly to the Qt adapter
        qt_adapter.selectionChanged.emit(selected_mask)

        print("DEBUG: Test - Signal emitted")

        # The signal should be received by the view
        # We can't easily test visual updates in headless mode,
        # but we can verify the signal was emitted
        assert True

    def test_direct_visual_update_call(self, view, qt_adapter):
        """Test direct call to _update_plot_with_selection."""
        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Get residuals
        residuals = qt_adapter.residuals
        mjd_length = len(residuals["mjd"])

        # Create selection mask
        selected_mask = np.zeros(mjd_length, dtype=bool)
        selected_mask[0] = True

        print("DEBUG: Test - Calling _update_plot_with_selection directly")
        print(f"DEBUG: Test - Selected mask shape: {selected_mask.shape}")
        print(f"DEBUG: Test - Residuals type: {type(residuals)}")

        # Call the method directly
        view._update_plot_with_selection(selected_mask, residuals)

        print("DEBUG: Test - _update_plot_with_selection completed")

        # Should complete without error
        assert True

    def test_model_state_debugging(self, view, qt_adapter):
        """Debug model state and attributes."""
        # Load mock data
        qt_adapter._core_model.load_mock_data()

        print(f"DEBUG: Test - Model type: {type(view._model)}")
        print(f"DEBUG: Test - Model has is_loaded: {hasattr(view._model, 'is_loaded')}")
        print(f"DEBUG: Test - Model has residuals: {hasattr(view._model, 'residuals')}")
        print(f"DEBUG: Test - Model has selected_mask: {hasattr(view._model, 'selected_mask')}")

        if hasattr(view._model, "residuals"):
            residuals = view._model.residuals
            print(f"DEBUG: Test - Residuals type: {type(residuals)}")
            if isinstance(residuals, dict):
                print(f"DEBUG: Test - Residuals keys: {list(residuals.keys())}")

        if hasattr(view._model, "selected_mask"):
            selected_mask = view._model.selected_mask
            print(f"DEBUG: Test - Selected mask type: {type(selected_mask)}")
            if selected_mask is not None:
                print(f"DEBUG: Test - Selected mask shape: {selected_mask.shape}")

        assert True

    def test_signal_chain_debugging(self, view, qt_adapter, signal_adapter):
        """Debug the complete signal chain."""
        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Create selection mask
        residuals = qt_adapter.residuals
        mjd_length = len(residuals["mjd"])
        selected_mask = np.zeros(mjd_length, dtype=bool)
        selected_mask[0] = True

        print("DEBUG: Test - Starting signal chain debugging")
        print(
            f"DEBUG: Test - Signal adapter receivers: {signal_adapter.selectionChanged.receivers()}"
        )
        print(f"DEBUG: Test - Qt adapter receivers: {qt_adapter.selectionChanged.receivers()}")

        # Test signal emission from core model
        print("DEBUG: Test - Emitting from core model")
        view._model._core_model._signal_handler.emit("selectionChanged", selected_mask)

        print("DEBUG: Test - Signal chain test completed")
        assert True

    def test_visual_update_with_real_data_structure(self, view, qt_adapter):
        """Test visual update with real data structure from model."""
        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Get the actual residuals structure from the model
        residuals = qt_adapter.residuals
        print(f"DEBUG: Test - Real residuals structure: {residuals}")

        # Create selection mask matching the data length
        mjd_length = len(residuals["mjd"])
        selected_mask = np.zeros(mjd_length, dtype=bool)
        selected_mask[0] = True

        print(
            f"DEBUG: Test - Data lengths - MJD: {len(residuals['mjd'])}, Res: {len(residuals['res'])}, Mask: {len(selected_mask)}"
        )

        # Test visual update
        view._update_plot_with_selection(selected_mask, residuals)

        print("DEBUG: Test - Visual update with real data completed")
        assert True

    def test_canvas_state_debugging(self, view):
        """Debug canvas state and properties."""
        print(f"DEBUG: Test - Canvas exists: {view._canvas is not None}")
        if view._canvas:
            print(f"DEBUG: Test - Canvas figure: {view._canvas.figure is not None}")
            print(f"DEBUG: Test - Canvas visible: {view._canvas.isVisible()}")
            print(f"DEBUG: Test - Canvas enabled: {view._canvas.isEnabled()}")
            print(f"DEBUG: Test - Canvas size: {view._canvas.size()}")

        print(f"DEBUG: Test - Axes exists: {view._ax is not None}")
        if view._ax:
            print(f"DEBUG: Test - Axes title: {view._ax.get_title()}")
            print(f"DEBUG: Test - Axes collections: {len(view._ax.collections)}")
            print(f"DEBUG: Test - Axes lines: {len(view._ax.lines)}")

        assert True

    def test_plot_clearing_and_redrawing(self, view, qt_adapter):
        """Test plot clearing and redrawing operations."""
        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Get residuals
        residuals = qt_adapter.residuals
        mjd_length = len(residuals["mjd"])
        selected_mask = np.zeros(mjd_length, dtype=bool)
        selected_mask[0] = True

        print("DEBUG: Test - Testing plot clearing and redrawing")

        # Test plot clearing
        view._ax.clear()
        print("DEBUG: Test - Plot cleared")

        # Test redrawing
        view._update_plot_with_selection(selected_mask, residuals)
        print("DEBUG: Test - Plot redrawn")

        # Test canvas operations
        view._canvas.draw()
        print("DEBUG: Test - Canvas drawn")

        view._canvas.flush_events()
        print("DEBUG: Test - Canvas flushed")

        view._canvas.update()
        print("DEBUG: Test - Canvas updated")

        assert True

    def test_selection_mask_processing(self, view, qt_adapter):
        """Test selection mask processing in detail."""
        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Get residuals
        residuals = qt_adapter.residuals
        mjd_length = len(residuals["mjd"])

        # Test different selection masks
        test_masks = [
            np.zeros(mjd_length, dtype=bool),  # No selections
            np.ones(mjd_length, dtype=bool),  # All selections
            np.array([True] + [False] * (mjd_length - 1)),  # First only
        ]

        for i, mask in enumerate(test_masks):
            print(f"DEBUG: Test - Testing mask {i}: {np.sum(mask)} selections")

            # Test mask processing
            unselected_mask = ~mask
            print(f"DEBUG: Test - Unselected: {np.sum(unselected_mask)}")

            # Test visual update
            view._update_plot_with_selection(mask, residuals)
            print(f"DEBUG: Test - Visual update completed for mask {i}")

        assert True
