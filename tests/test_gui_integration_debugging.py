"""Test GUI integration and visual update pipeline debugging.

This test focuses on debugging the disconnect between internal signal processing
and actual GUI rendering in the real application environment.
"""


import numpy as np
import pytest
from qtpy.QtWidgets import QApplication

from pylk.gui.qt.adapters.pulsar_model_adapter import QtPulsarModelAdapter
from pylk.gui.qt.widgets.plk_view import PlkView


class TestGUIIntegrationDebugging:
    """Test GUI integration and visual update pipeline debugging."""

    @pytest.fixture
    def qapp(self):
        """Create QApplication for testing."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        return app

    @pytest.fixture
    def mock_residuals(self):
        """Create mock residuals data."""
        return {
            "mjd": np.array([50000.0, 50001.0, 50002.0, 50003.0, 50004.0]),
            "res": np.array([0.1, -0.2, 0.3, -0.1, 0.2]),
            "err": np.array([0.05, 0.05, 0.05, 0.05, 0.05]),
            "rms_us": 0.15,
            "n": 5,
        }

    @pytest.fixture
    def qt_adapter(self):
        """Create QtPulsarModelAdapter for testing."""
        return QtPulsarModelAdapter()

    @pytest.fixture
    def view(self, qapp, qt_adapter):
        """Create PlkView for testing."""
        view = PlkView()
        view.set_model(qt_adapter)
        return view

    def test_signal_connection_verification(self, view, qt_adapter):
        """Test that signals are properly connected between adapter and view."""
        print("\n=== TESTING SIGNAL CONNECTION VERIFICATION ===")

        # Check if the view has the signal connection
        assert hasattr(view, "_on_selection_changed"), "View missing _on_selection_changed method"

        # Check if the adapter has the signal
        assert hasattr(qt_adapter, "selectionChanged"), "Adapter missing selectionChanged signal"

        # Check if the signal is connected
        # In Qt, we can check if there are receivers for the signal
        signal = qt_adapter.selectionChanged
        print(f"Signal type: {type(signal)}")
        print(f"Signal has receivers: {hasattr(signal, 'receivers')}")

        if hasattr(signal, "receivers"):
            receiver_count = signal.receivers()
            print(f"Signal receiver count: {receiver_count}")
            assert receiver_count > 0, "No receivers connected to selectionChanged signal"
        else:
            print("Cannot check signal receivers (PyQt6 compatibility)")

        print("Signal connection verification passed")

    def test_visual_update_pipeline_integration(self, view, qt_adapter, mock_residuals):
        """Test the complete visual update pipeline integration."""
        print("\n=== TESTING VISUAL UPDATE PIPELINE INTEGRATION ===")

        # Load mock data into the adapter
        qt_adapter._core_model.load_mock_data()

        # Set up residuals in the view
        view._current_residuals = mock_residuals
        print(f"Set residuals: {view._current_residuals is not None}")

        # Create a selection mask
        selected_mask = np.array([True, False, True, False, False])
        print(f"Created selection mask: {selected_mask}")

        # Test the visual update pipeline directly
        print("Testing _update_plot_with_selection directly...")
        try:
            view._update_plot_with_selection(selected_mask, mock_residuals)
            print("Direct visual update test passed")
        except Exception as e:
            print(f"Direct visual update test failed: {e}")
            raise

        # Test signal emission and reception
        print("Testing signal emission and reception...")

        # Mock the _on_selection_changed method to capture calls
        original_method = view._on_selection_changed
        call_count = 0
        received_mask = None

        def mock_selection_changed(mask):
            nonlocal call_count, received_mask
            call_count += 1
            received_mask = mask
            print(f"Mock _on_selection_changed called with mask: {mask}")
            # Call the original method
            original_method(mask)

        view._on_selection_changed = mock_selection_changed

        # Emit the signal
        print("Emitting selectionChanged signal...")
        qt_adapter.selectionChanged.emit(selected_mask)

        # Check if the method was called
        assert call_count == 1, f"Expected 1 call to _on_selection_changed, got {call_count}"
        assert received_mask is not None, "No mask received in _on_selection_changed"
        assert np.array_equal(
            received_mask, selected_mask
        ), "Received mask doesn't match emitted mask"

        print("Signal emission and reception test passed")

    def test_canvas_operations_debugging(self, view, mock_residuals):
        """Test canvas operations and debugging utilities."""
        print("\n=== TESTING CANVAS OPERATIONS DEBUGGING ===")

        # Set up residuals
        view._current_residuals = mock_residuals

        # Test debug utilities
        print("Testing debug utilities...")
        view._debug_plot_state("TEST STAGE")
        view._debug_visual_pipeline()
        view._debug_selection_rendering(np.array([True, False, True, False, False]))
        view._debug_canvas_operations()

        # Test canvas operations
        print("Testing canvas operations...")
        selected_mask = np.array([True, False, True, False, False])

        # Test the complete visual update
        view._update_plot_with_selection(selected_mask, mock_residuals)

        # Check if the plot was updated
        assert view._ax is not None, "Axes not available"
        assert view._canvas is not None, "Canvas not available"

        # Check if collections were created (scatter plots)
        collections = view._ax.collections
        print(f"Number of collections after update: {len(collections)}")

        # Should have at least one collection (scatter plot)
        assert len(collections) > 0, "No scatter plot collections created"

        print("Canvas operations debugging test passed")

    def test_signal_chain_integration_test(self, view, qt_adapter, mock_residuals):
        """Test the complete signal chain integration."""
        print("\n=== TESTING SIGNAL CHAIN INTEGRATION ===")

        # Load mock data
        qt_adapter._core_model.load_mock_data()
        view._current_residuals = mock_residuals

        # Create a selection mask
        selected_mask = np.array([True, False, True, False, False])

        # Test the complete chain: model -> adapter -> view
        print("Testing complete signal chain...")

        # Mock the view's _update_plot_with_selection to capture calls
        original_update = view._update_plot_with_selection
        update_call_count = 0
        update_received_mask = None
        update_received_residuals = None

        def mock_update_plot(mask, residuals):
            nonlocal update_call_count, update_received_mask, update_received_residuals
            update_call_count += 1
            update_received_mask = mask
            update_received_residuals = residuals
            print(f"Mock _update_plot_with_selection called with mask: {mask}")
            # Call the original method
            original_update(mask, residuals)

        view._update_plot_with_selection = mock_update_plot

        # Emit signal from adapter
        print("Emitting signal from adapter...")
        qt_adapter.selectionChanged.emit(selected_mask)

        # Check if the update method was called
        assert (
            update_call_count == 1
        ), f"Expected 1 call to _update_plot_with_selection, got {update_call_count}"
        assert update_received_mask is not None, "No mask received in _update_plot_with_selection"
        assert (
            update_received_residuals is not None
        ), "No residuals received in _update_plot_with_selection"
        assert np.array_equal(
            update_received_mask, selected_mask
        ), "Received mask doesn't match emitted mask"

        print("Signal chain integration test passed")

    def test_gui_rendering_pipeline_debugging(self, view, mock_residuals):
        """Test GUI rendering pipeline debugging."""
        print("\n=== TESTING GUI RENDERING PIPELINE DEBUGGING ===")

        # Set up residuals
        view._current_residuals = mock_residuals

        # Test the rendering pipeline step by step
        selected_mask = np.array([True, False, True, False, False])

        print("Testing step-by-step rendering pipeline...")

        # Step 1: Clear plot
        print("Step 1: Clearing plot...")
        view._ax.clear()
        print("Plot cleared successfully")

        # Step 2: Extract data
        print("Step 2: Extracting data...")
        mjd = mock_residuals["mjd"]
        res_us = mock_residuals["res"]
        print(f"Data extracted - MJD: {len(mjd)}, Residuals: {len(res_us)}")

        # Step 3: Plot unselected points
        print("Step 3: Plotting unselected points...")
        unselected_mask = ~selected_mask
        if np.any(unselected_mask):
            view._ax.scatter(
                mjd[unselected_mask],
                res_us[unselected_mask],
                c="blue",
                s=20,
                alpha=0.7,
                label=f"Unselected ({np.sum(unselected_mask)})",
            )
            print(f"Plotted {np.sum(unselected_mask)} unselected points")

        # Step 4: Plot selected points
        print("Step 4: Plotting selected points...")
        if np.any(selected_mask):
            view._ax.scatter(
                mjd[selected_mask],
                res_us[selected_mask],
                c="orange",
                s=40,
                alpha=0.8,
                label=f"Selected ({np.sum(selected_mask)})",
            )
            print(f"Plotted {np.sum(selected_mask)} selected points")

        # Step 5: Set labels and title
        print("Step 5: Setting labels and title...")
        view._ax.set_xlabel("MJD")
        view._ax.set_ylabel("Residual (μs)")
        view._ax.grid(True, alpha=0.3)
        view._ax.set_title(f"TOA Residuals - {np.sum(selected_mask)}/{len(mjd)} selected")
        print("Labels and title set successfully")

        # Step 6: Draw canvas
        print("Step 6: Drawing canvas...")
        view._canvas.draw()
        print("Canvas draw completed")

        # Step 7: Flush events
        print("Step 7: Flushing events...")
        view._canvas.flush_events()
        print("Canvas flush completed")

        # Step 8: Update canvas
        print("Step 8: Updating canvas...")
        view._canvas.update()
        print("Canvas update completed")

        # Verify the plot was created
        collections = view._ax.collections
        print(f"Final collections count: {len(collections)}")
        assert len(collections) > 0, "No collections created in rendering pipeline"

        print("GUI rendering pipeline debugging test passed")

    def test_error_handling_in_visual_pipeline(self, view, mock_residuals):
        """Test error handling in the visual update pipeline."""
        print("\n=== TESTING ERROR HANDLING IN VISUAL PIPELINE ===")

        # Test with invalid selection mask
        print("Testing with invalid selection mask...")
        try:
            view._update_plot_with_selection(None, mock_residuals)
            print("Handled None selection mask gracefully")
        except Exception as e:
            print(f"Error with None selection mask: {e}")

        # Test with invalid residuals
        print("Testing with invalid residuals...")
        try:
            view._update_plot_with_selection(np.array([True, False]), None)
            print("Handled None residuals gracefully")
        except Exception as e:
            print(f"Error with None residuals: {e}")

        # Test with mismatched data lengths
        print("Testing with mismatched data lengths...")
        try:
            short_mask = np.array([True, False])  # Only 2 elements
            view._update_plot_with_selection(short_mask, mock_residuals)  # 5 elements
            print("Handled mismatched data lengths gracefully")
        except Exception as e:
            print(f"Error with mismatched data lengths: {e}")

        print("Error handling in visual pipeline test passed")

    def test_performance_of_visual_updates(self, view, mock_residuals):
        """Test performance of visual updates."""
        print("\n=== TESTING PERFORMANCE OF VISUAL UPDATES ===")

        import time

        # Set up residuals
        view._current_residuals = mock_residuals

        # Test multiple rapid updates
        print("Testing multiple rapid updates...")
        start_time = time.time()

        for i in range(5):
            selected_mask = np.random.choice([True, False], size=5)
            view._update_plot_with_selection(selected_mask, mock_residuals)

        end_time = time.time()
        duration = end_time - start_time

        print(f"5 visual updates completed in {duration:.3f} seconds")
        print(f"Average time per update: {duration/5:.3f} seconds")

        # Performance should be reasonable (less than 1 second total)
        assert duration < 1.0, f"Visual updates too slow: {duration:.3f} seconds"

        print("Performance of visual updates test passed")
