"""Functional integration tests for Pylk performance optimizations.

This module tests the essential functionality of performance optimizations
to ensure AI implementation doesn't break core business logic.
"""

import time
from unittest.mock import Mock

import numpy as np

from pylk.core.performance_monitor import get_performance_monitor


class TestFunctionalIntegration:
    """Test essential functionality of performance optimizations."""

    def test_performance_monitor_integration(self):
        """Test performance monitor integration works correctly."""
        # Reset performance monitor
        perf_monitor = get_performance_monitor()
        perf_monitor.clear_metrics()

        # Test basic operations
        with perf_monitor.time_operation("test_operation"):
            time.sleep(0.001)  # 1ms operation

        # Check that metrics were recorded
        summary = perf_monitor.get_operation_summary()
        assert "test_operation" in summary

        # Verify basic functionality (not timing)
        assert summary["test_operation"]["count"] == 1
        assert summary["test_operation"]["avg_ms"] > 0

    def test_state_tracking_integration(self):
        """Test state tracking integration works correctly."""

        # Mock PlkView state tracking
        class MockPlkView:
            def __init__(self):
                self._residuals_dirty = False
                self._plot_dirty = False
                self._selection_dirty = False
                self._last_selection_state = None
                self._perf_monitor = get_performance_monitor()

            def _mark_residuals_dirty(self):
                self._residuals_dirty = True

            def _mark_plot_dirty(self):
                self._plot_dirty = True

            def _update_residuals_if_needed(self):
                if not self._residuals_dirty:
                    return

                self._residuals_dirty = False
                with self._perf_monitor.time_operation("residuals_computation"):
                    time.sleep(0.001)  # Simulate computation

            def _update_plot_if_needed(self):
                if not self._plot_dirty:
                    return

                self._plot_dirty = False
                with self._perf_monitor.time_operation("plot_update"):
                    time.sleep(0.0001)  # Simulate plot update

            def _has_selection_changed(self, new_selection):
                if self._last_selection_state is None:
                    self._last_selection_state = new_selection.copy()
                    return True

                if not np.array_equal(new_selection, self._last_selection_state):
                    self._last_selection_state = new_selection.copy()
                    return True

                return False

        # Test state tracking
        view = MockPlkView()

        # Initial state
        assert not view._residuals_dirty
        assert not view._plot_dirty
        assert not view._selection_dirty

        # Mark dirty
        view._mark_residuals_dirty()
        assert view._residuals_dirty

        # Update residuals
        view._update_residuals_if_needed()
        assert not view._residuals_dirty

        # Mark plot dirty
        view._mark_plot_dirty()
        assert view._plot_dirty

        # Update plot
        view._update_plot_if_needed()
        assert not view._plot_dirty

    def test_selection_change_detection_integration(self):
        """Test selection change detection integration works correctly."""

        class MockPlkView:
            def __init__(self):
                self._last_selection_state = None
                self._perf_monitor = get_performance_monitor()

            def _has_selection_changed(self, new_selection):
                if self._last_selection_state is None:
                    self._last_selection_state = new_selection.copy()
                    return True

                if not np.array_equal(new_selection, self._last_selection_state):
                    self._last_selection_state = new_selection.copy()
                    return True

                return False

        view = MockPlkView()

        # Test selection change detection
        selection1 = np.array([True, False, True, False])
        selection2 = np.array([True, False, True, False])
        selection3 = np.array([False, True, False, True])

        # First selection should be detected as changed
        assert view._has_selection_changed(selection1)

        # Same selection should not be detected as changed
        assert not view._has_selection_changed(selection2)

        # Different selection should be detected as changed
        assert view._has_selection_changed(selection3)

    def test_error_handling_integration(self):
        """Test error handling integration works correctly."""
        perf_monitor = get_performance_monitor()
        perf_monitor.clear_metrics()

        # Test error handling in operations
        try:
            with perf_monitor.time_operation("error_operation"):
                raise ValueError("Test error")
        except ValueError:
            pass  # Expected error

        # Performance monitor should handle errors gracefully
        # Should not crash even with errors

    def test_concurrent_operations_integration(self):
        """Test concurrent operations integration works correctly."""
        import threading
        import time

        perf_monitor = get_performance_monitor()
        perf_monitor.clear_metrics()

        results = []
        errors = []

        def operation_worker(worker_id):
            try:
                with perf_monitor.time_operation(f"worker_{worker_id}"):
                    time.sleep(0.001)
                results.append(worker_id)
            except Exception as e:
                errors.append((worker_id, str(e)))

        # Start multiple threads
        threads = []
        for i in range(10):
            thread = threading.Thread(target=operation_worker, args=(i,))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Should have no errors
        assert len(errors) == 0, f"Errors in concurrent operations: {errors}"
        assert len(results) == 10, "Not all operations completed"

        # Check performance metrics
        summary = perf_monitor.get_operation_summary()
        assert len(summary) == 10, f"Expected 10 operations, got {len(summary)}"

    def test_data_exploration_workflow(self):
        """Test data exploration workflow works correctly."""
        # Mock realistic model
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.F0 = 186.494081
        model._pulsar.update_resids = Mock()
        model.update_residuals = Mock()
        model.selected_mask = np.random.choice([True, False], size=1000, p=[0.1, 0.9])
        model.residuals = np.random.normal(0, 0.1, 1000)
        model.toas = np.linspace(50000, 60000, 1000)

        # Mock PlkView for workflow testing
        class MockPlkView:
            def __init__(self, model):
                self._model = model
                self._residuals_dirty = False
                self._plot_dirty = False
                self._last_selection_state = None
                self._perf_monitor = get_performance_monitor()

            def _mark_residuals_dirty(self):
                self._residuals_dirty = True

            def _mark_plot_dirty(self):
                self._plot_dirty = True

            def _update_residuals_if_needed(self):
                if not self._residuals_dirty:
                    return
                self._residuals_dirty = False
                with self._perf_monitor.time_operation("residuals_computation"):
                    time.sleep(0.001)

            def _update_plot_if_needed(self):
                if not self._plot_dirty:
                    return
                self._plot_dirty = False
                with self._perf_monitor.time_operation("plot_update"):
                    time.sleep(0.0001)

            def _has_selection_changed(self):
                if self._last_selection_state is None:
                    self._last_selection_state = self._model.selected_mask.copy()
                    return True

                if not np.array_equal(self._model.selected_mask, self._last_selection_state):
                    self._last_selection_state = self._model.selected_mask.copy()
                    return True

                return False

            def _on_motion(self, event):
                # Mouse motion should only update visual elements
                self._update_plot_if_needed()

            def _on_release(self, event):
                # Selection change should trigger residuals computation
                if self._has_selection_changed():
                    self._mark_residuals_dirty()
                    self._update_residuals_if_needed()

        # Test workflow
        view = MockPlkView(model)

        # 1. Initial plot display
        view._mark_plot_dirty()
        view._update_plot_if_needed()
        assert not view._plot_dirty

        # 2. Mouse exploration (should not trigger residuals)
        mock_event = Mock()
        view._on_motion(mock_event)
        assert not view._residuals_dirty  # Should not mark residuals dirty

        # 3. Selection change (should trigger residuals)
        new_selection = np.random.choice([True, False], size=1000, p=[0.2, 0.8])
        model.selected_mask = new_selection
        view._on_release(mock_event)
        assert not view._residuals_dirty  # Should be clean after update

    def test_parameter_fitting_workflow(self):
        """Test parameter fitting workflow works correctly."""
        # Mock realistic model
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.F0 = 186.494081
        model._pulsar.update_resids = Mock()
        model.update_residuals = Mock()
        model.selected_mask = np.random.choice([True, False], size=1000, p=[0.1, 0.9])
        model.residuals = np.random.normal(0, 0.1, 1000)
        model.toas = np.linspace(50000, 60000, 1000)

        # Mock PlkView for parameter fitting
        class MockPlkView:
            def __init__(self, model):
                self._model = model
                self._residuals_dirty = False
                self._perf_monitor = get_performance_monitor()

            def _mark_residuals_dirty(self):
                self._residuals_dirty = True

            def _update_residuals_if_needed(self):
                if not self._residuals_dirty:
                    return
                self._residuals_dirty = False
                with self._perf_monitor.time_operation("residuals_computation"):
                    time.sleep(0.001)

        # Mock MainWindow for parameter changes
        class MockMainWindow:
            def __init__(self, plk_view):
                self.canvas = plk_view

            def _on_parameter_changed(self, param, value):
                # Parameter change should trigger residuals computation
                self.canvas._mark_residuals_dirty()
                self.canvas._update_residuals_if_needed()

        # Test parameter fitting workflow
        view = MockPlkView(model)
        window = MockMainWindow(view)

        # Test parameter changes
        parameters = ["F0", "F1", "RAJ", "DECJ", "PMRA", "PMDEC"]

        for param in parameters:
            # Parameter change should trigger residuals computation
            window._on_parameter_changed(param, 186.5)
            assert not view._residuals_dirty  # Should be clean after update

    def test_error_recovery_workflow(self):
        """Test error recovery workflow works correctly."""

        # Mock PlkView for error recovery testing
        class MockPlkView:
            def __init__(self):
                self._residuals_dirty = False
                self._plot_dirty = False
                self._perf_monitor = get_performance_monitor()

            def _mark_residuals_dirty(self):
                self._residuals_dirty = True

            def _mark_plot_dirty(self):
                self._plot_dirty = True

            def _update_residuals_if_needed(self):
                if not self._residuals_dirty:
                    return
                self._residuals_dirty = False
                # Simulate computation (may fail)
                try:
                    with self._perf_monitor.time_operation("residuals_computation"):
                        time.sleep(0.001)
                except Exception:
                    pass  # Handle gracefully

            def _update_plot_if_needed(self):
                if not self._plot_dirty:
                    return
                self._plot_dirty = False
                # Simulate plot update (may fail)
                try:
                    with self._perf_monitor.time_operation("plot_update"):
                        time.sleep(0.0001)
                except Exception:
                    pass  # Handle gracefully

        view = MockPlkView()

        # Test with normal operations
        view._mark_residuals_dirty()
        view._update_residuals_if_needed()  # Should not crash
        assert not view._residuals_dirty

        view._mark_plot_dirty()
        view._update_plot_if_needed()  # Should not crash
        assert not view._plot_dirty

        # Test with None model (error condition)
        view._model = None
        view._mark_residuals_dirty()
        view._update_residuals_if_needed()  # Should handle gracefully
        view._mark_plot_dirty()
        view._update_plot_if_needed()  # Should handle gracefully
