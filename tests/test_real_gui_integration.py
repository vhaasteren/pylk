"""Test real GUI integration with data consistency fixes.

This test verifies that the fixes for data consistency, signal reception,
and coordinate conversion work correctly in a real GUI environment.
"""


import numpy as np
import pytest
from qtpy.QtWidgets import QApplication

from pylk.gui.qt.adapters.pulsar_model_adapter import QtPulsarModelAdapter
from pylk.gui.qt.widgets.plk_view import PlkView


class TestRealGUIIntegration:
    """Test real GUI integration with fixes."""

    @pytest.fixture
    def qapp(self):
        """Create QApplication for testing."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        return app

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

    def test_data_consistency_after_deletion(self, view, qt_adapter):
        """Test that data remains consistent after TOA deletion."""
        print("\n=== TESTING DATA CONSISTENCY AFTER DELETION ===")

        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Wait for residuals to be processed
        import time

        time.sleep(0.1)

        # Verify initial data consistency
        residuals = getattr(view, "_current_residuals", None)
        assert residuals is not None, "Residuals not loaded"

        initial_mjd_len = len(residuals.get("mjd", []))
        initial_res_len = len(residuals.get("res", []))
        print(f"Initial data lengths - MJD: {initial_mjd_len}, Res: {initial_res_len}")
        assert initial_mjd_len == initial_res_len, "Initial data lengths don't match"

        # Select some TOAs for deletion
        qt_adapter.toggle_selection(0)
        qt_adapter.toggle_selection(1)
        qt_adapter.toggle_selection(2)

        # Delete selected TOAs
        print("Deleting selected TOAs...")
        qt_adapter.delete_selected_toas()

        # Wait for deletion to complete
        time.sleep(0.1)

        # Verify data consistency after deletion
        residuals_after = getattr(view, "_current_residuals", None)
        assert residuals_after is not None, "Residuals not available after deletion"

        after_mjd_len = len(residuals_after.get("mjd", []))
        after_res_len = len(residuals_after.get("res", []))
        print(f"After deletion data lengths - MJD: {after_mjd_len}, Res: {after_res_len}")

        assert after_mjd_len == after_res_len, "Data lengths don't match after deletion"
        assert after_mjd_len < initial_mjd_len, "Data length should decrease after deletion"
        assert (
            after_mjd_len == initial_mjd_len - 3
        ), f"Expected {initial_mjd_len - 3} TOAs, got {after_mjd_len}"

        print("✅ Data consistency after deletion test passed")

    def test_coordinate_conversion_with_consistent_data(self, view, qt_adapter):
        """Test coordinate conversion works with consistent data."""
        print("\n=== TESTING COORDINATE CONVERSION WITH CONSISTENT DATA ===")

        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Wait for residuals to be processed
        import time

        time.sleep(0.1)

        # Test coordinate conversion
        residuals = getattr(view, "_current_residuals", None)
        assert residuals is not None, "Residuals not available"

        mjd = residuals.get("mjd", [])
        res = residuals.get("res", [])

        if len(mjd) > 0 and len(res) > 0:
            # Test coordinate conversion with valid data
            test_x = float(mjd[0])
            test_y = float(res[0])

            print(f"Testing coordinate conversion at ({test_x}, {test_y})")
            result = view._coord_to_point(test_x, test_y)

            assert result is not None, "Coordinate conversion failed"
            assert isinstance(result, int), "Coordinate conversion should return integer index"
            assert 0 <= result < len(mjd), f"Index {result} out of range [0, {len(mjd)})"

            print(f"✅ Coordinate conversion successful - index: {result}")
        else:
            print("⚠️ No data available for coordinate conversion test")

    def test_signal_reception_after_fixes(self, view, qt_adapter):
        """Test that signals are properly received after fixes."""
        print("\n=== TESTING SIGNAL RECEPTION AFTER FIXES ===")

        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Wait for residuals to be processed
        import time

        time.sleep(0.1)

        # Track signal reception
        signal_received = False
        received_mask = None

        def mock_selection_changed(mask):
            nonlocal signal_received, received_mask
            signal_received = True
            received_mask = mask
            print(f"Signal received with mask: {mask}")
            # Call original method
            view._on_selection_changed(mask)

        # Replace the method temporarily
        original_method = view._on_selection_changed
        view._on_selection_changed = mock_selection_changed

        try:
            # Perform selection operation
            print("Performing selection operation...")
            qt_adapter.toggle_selection(0)

            # Check if signal was received
            assert signal_received, "Selection signal not received"
            assert received_mask is not None, "No mask received in signal"
            assert isinstance(received_mask, np.ndarray), "Received mask is not numpy array"

            print("✅ Signal reception test passed")
        finally:
            # Restore original method
            view._on_selection_changed = original_method

    def test_visual_update_pipeline_after_fixes(self, view, qt_adapter):
        """Test that visual update pipeline works after fixes."""
        print("\n=== TESTING VISUAL UPDATE PIPELINE AFTER FIXES ===")

        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Wait for residuals to be processed
        import time

        time.sleep(0.1)

        # Get residuals data
        residuals = getattr(view, "_current_residuals", None)
        assert residuals is not None, "Residuals not available"

        # Create selection mask
        mjd_len = len(residuals.get("mjd", []))
        selected_mask = np.zeros(mjd_len, dtype=bool)
        selected_mask[0] = True  # Select first TOA

        print(f"Testing visual update with {np.sum(selected_mask)} selected TOAs out of {mjd_len}")

        # Test visual update pipeline
        try:
            view._update_plot_with_selection(selected_mask, residuals)
            print("✅ Visual update pipeline test passed")
        except Exception as e:
            print(f"❌ Visual update pipeline test failed: {e}")
            raise

    def test_end_to_end_workflow(self, view, qt_adapter):
        """Test complete end-to-end workflow with fixes."""
        print("\n=== TESTING END-TO-END WORKFLOW ===")

        # Load mock data
        qt_adapter._core_model.load_mock_data()

        # Wait for residuals to be processed
        import time

        time.sleep(0.1)

        # Step 1: Area selection
        print("Step 1: Area selection")
        qt_adapter.select_area(55000, 56000, -0.1, 0.1)
        time.sleep(0.1)

        # Step 2: Individual selection
        print("Step 2: Individual selection")
        qt_adapter.toggle_selection(0)
        time.sleep(0.1)

        # Step 3: Deletion
        print("Step 3: Deletion")
        qt_adapter.delete_selected_toas()
        time.sleep(0.1)

        # Step 4: Verify data consistency
        print("Step 4: Verify data consistency")
        residuals = getattr(view, "_current_residuals", None)
        assert residuals is not None, "Residuals not available after workflow"

        mjd_len = len(residuals.get("mjd", []))
        res_len = len(residuals.get("res", []))
        assert mjd_len == res_len, f"Data length mismatch: MJD={mjd_len}, Res={res_len}"

        print(f"✅ End-to-end workflow completed - {mjd_len} TOAs remaining")
        print("✅ All workflow steps completed successfully")
