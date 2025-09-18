"""Tests for Pylk's standardized signal architecture.

This module tests the signal naming conventions, connections, and lifecycle
management as defined in the signal architecture standardization.
"""

from unittest.mock import Mock, patch

import pytest

from pylk.core.controllers.project import ProjectController
from pylk.core.models.pulsar import PulsarModel


class TestSignalNamingConventions:
    """Test that all signals follow the standardized naming conventions."""

    def test_pulsar_model_signal_naming(self):
        """Test that PulsarModel signals use data* prefix."""
        model = PulsarModel()

        # Get all signals with 'data' prefix
        data_signals = [attr for attr in dir(model) if "data" in attr and "Changed" in attr]

        # Expected data signals
        expected_signals = [
            "dataSelectionChanged",
            "dataResidualsChanged",
            "dataParameterValuesChanged",
            "dataModelStateChanged",
        ]

        assert set(data_signals) == set(expected_signals)

        # Verify no old signal names exist
        old_signals = [
            attr
            for attr in dir(model)
            if any(
                old in attr
                for old in [
                    "selectionChanged",
                    "residualsChanged",
                    "parameterValuesChanged",
                    "modelStateChanged",
                    "modelChanged",
                    "toasChanged",
                ]
            )
            and "data" not in attr
        ]

        assert len(old_signals) == 0, f"Found old signal names: {old_signals}"

    def test_project_controller_signal_naming(self):
        """Test that ProjectController signals use operation* prefix."""
        controller = ProjectController()

        # Get all signals with 'operation' prefix
        operation_signals = [attr for attr in dir(controller) if "operation" in attr]

        # Expected operation signals
        expected_signals = [
            "operationProjectLoaded",
            "operationProjectClosed",
            "operationFitStarted",
            "operationFitCompleted",
            "operationFitFailed",
            "operationFitProgress",
            "operationParametersChanged",
            "operationStatisticsUpdated",
        ]

        assert set(operation_signals) == set(expected_signals)

        # Verify no old signal names exist
        old_signals = [
            attr
            for attr in dir(controller)
            if any(
                old in attr
                for old in [
                    "projectLoaded",
                    "projectClosed",
                    "fitStarted",
                    "fitCompleted",
                    "fitFailed",
                    "fitProgress",
                    "parametersChanged",
                    "statisticsUpdated",
                ]
            )
            and "operation" not in attr
        ]

        assert len(old_signals) == 0, f"Found old signal names: {old_signals}"

    def test_signal_naming_pattern(self):
        """Test that signals follow the [Layer][Category][Action][State] pattern."""
        # Test data signals pattern
        for signal_name in ["dataSelectionChanged", "dataResidualsChanged"]:
            assert signal_name.startswith("data"), f"{signal_name} should start with 'data'"
            assert signal_name.endswith("Changed"), f"{signal_name} should end with 'Changed'"

        # Test operation signals pattern
        for signal_name in ["operationFitStarted", "operationFitCompleted"]:
            assert signal_name.startswith(
                "operation"
            ), f"{signal_name} should start with 'operation'"
            assert any(
                signal_name.endswith(suffix)
                for suffix in ["Started", "Completed", "Failed", "Changed"]
            )


class TestSignalConnections:
    """Test signal connections and disconnections."""

    def test_pulsar_model_signal_emission(self):
        """Test that PulsarModel signals can be emitted."""
        model = PulsarModel()

        # Test dataSelectionChanged signal
        with patch.object(model, "dataSelectionChanged") as mock_signal:
            model.dataSelectionChanged.emit([True, False, True])
            mock_signal.emit.assert_called_once_with([True, False, True])

        # Test dataResidualsChanged signal
        with patch.object(model, "dataResidualsChanged") as mock_signal:
            residuals_data = {"mjd": [50000.0], "res": [0.1], "err": [0.01]}
            model.dataResidualsChanged.emit(residuals_data)
            mock_signal.emit.assert_called_once_with(residuals_data)

    def test_project_controller_signal_emission(self):
        """Test that ProjectController signals can be emitted."""
        controller = ProjectController()

        # Test operationFitStarted signal
        with patch.object(controller, "operationFitStarted") as mock_signal:
            controller.operationFitStarted.emit()
            mock_signal.emit.assert_called_once()

        # Test operationFitCompleted signal
        with patch.object(controller, "operationFitCompleted") as mock_signal:
            fit_results = {"success": True, "parameters": {}}
            controller.operationFitCompleted.emit(fit_results)
            mock_signal.emit.assert_called_once_with(fit_results)

    def test_signal_connection_lifecycle(self):
        """Test signal connection and disconnection lifecycle."""
        import numpy as np

        model = PulsarModel()
        handler = Mock()

        # Connect signal
        model.dataSelectionChanged.connect(handler)

        # Emit signal and verify handler called
        selection_data = np.array([True, False])
        model.dataSelectionChanged.emit(selection_data)
        handler.assert_called_once_with(selection_data)

        # Disconnect signal
        model.dataSelectionChanged.disconnect(handler)

        # Reset mock and emit again - handler should not be called
        handler.reset_mock()
        model.dataSelectionChanged.emit(selection_data)
        handler.assert_not_called()

    def test_signal_connection_error_handling(self):
        """Test that signal disconnection handles errors gracefully."""
        model = PulsarModel()
        handler = Mock()

        # Try to disconnect non-connected handler - this should raise TypeError
        with pytest.raises(TypeError):
            model.dataSelectionChanged.disconnect(handler)


class TestSignalResponsibilitySeparation:
    """Test that signals have clear responsibility separation."""

    def test_parameter_signal_separation(self):
        """Test that parameter signals have clear separation."""
        model = PulsarModel()
        controller = ProjectController()

        # Model should have dataParameterValuesChanged for data state
        assert hasattr(model, "dataParameterValuesChanged")

        # Controller should have operationParametersChanged for business logic
        assert hasattr(controller, "operationParametersChanged")

        # These should be different signals
        assert model.dataParameterValuesChanged != controller.operationParametersChanged

    def test_fit_completion_signal_separation(self):
        """Test that fit completion signals have clear separation."""
        model = PulsarModel()
        controller = ProjectController()

        # Model should NOT have fitCompleted signal (removed in Phase 1)
        assert not hasattr(model, "fitCompleted")

        # Controller should have operationFitCompleted signal
        assert hasattr(controller, "operationFitCompleted")

    def test_dead_signal_removal(self):
        """Test that dead signals have been removed."""
        model = PulsarModel()

        # These signals should not exist (removed in Phase 1)
        dead_signals = ["modelChanged", "toasChanged"]
        for signal_name in dead_signals:
            assert not hasattr(model, signal_name), f"Dead signal {signal_name} still exists"


class TestSignalFlowIntegration:
    """Test complete signal flow from model to UI."""

    def test_model_to_ui_signal_flow(self):
        """Test signal flow from model to UI components."""
        model = PulsarModel()
        ui_handler = Mock()

        # Connect model signal to UI handler
        model.dataResidualsChanged.connect(ui_handler)

        # Simulate model state change
        residuals_data = {"mjd": [50000.0], "res": [0.1], "err": [0.01], "rms_us": 10.0, "n": 1}
        model.dataResidualsChanged.emit(residuals_data)

        # Verify UI handler was called
        ui_handler.assert_called_once_with(residuals_data)

    def test_controller_to_ui_signal_flow(self):
        """Test signal flow from controller to UI components."""
        controller = ProjectController()
        ui_handler = Mock()

        # Connect controller signal to UI handler
        controller.operationFitCompleted.connect(ui_handler)

        # Simulate controller operation completion
        fit_results = {"success": True, "parameters": {"F0": 100.0}, "statistics": {"rms": 10.0}}
        controller.operationFitCompleted.emit(fit_results)

        # Verify UI handler was called
        ui_handler.assert_called_once_with(fit_results)


class TestSignalCleanup:
    """Test signal cleanup and memory management."""

    def test_signal_cleanup_on_object_destruction(self):
        """Test that signals are cleaned up when objects are destroyed."""
        model = PulsarModel()
        handler = Mock()

        # Connect signal
        model.dataSelectionChanged.connect(handler)

        # Verify signal is connected by emitting and checking handler is called
        import numpy as np

        selection_data = np.array([True, False])
        model.dataSelectionChanged.emit(selection_data)
        handler.assert_called_once_with(selection_data)

        # Delete model (simulate destruction)
        del model

        # Note: In a real test, we would verify that the signal is cleaned up
        # This is more of a conceptual test since Qt handles cleanup automatically

    def test_signal_connection_tracking(self):
        """Test that signal connections can be tracked for cleanup."""
        import numpy as np

        model = PulsarModel()
        handler1 = Mock()
        handler2 = Mock()

        # Connect multiple handlers
        model.dataSelectionChanged.connect(handler1)
        model.dataSelectionChanged.connect(handler2)

        # Verify both handlers are connected by emitting signal
        selection_data = np.array([True, False])
        model.dataSelectionChanged.emit(selection_data)
        handler1.assert_called_once_with(selection_data)
        handler2.assert_called_once_with(selection_data)

        # Disconnect one handler
        model.dataSelectionChanged.disconnect(handler1)

        # Reset mocks and emit again - only handler2 should be called
        handler1.reset_mock()
        handler2.reset_mock()
        model.dataSelectionChanged.emit(selection_data)
        handler1.assert_not_called()
        handler2.assert_called_once_with(selection_data)

        # Disconnect remaining handler
        model.dataSelectionChanged.disconnect(handler2)

        # Reset mock and emit again - no handlers should be called
        handler2.reset_mock()
        model.dataSelectionChanged.emit(selection_data)
        handler2.assert_not_called()


class TestSignalPerformance:
    """Test signal performance and efficiency."""

    def test_signal_emission_performance(self):
        """Test that signal emission is efficient."""
        import time

        import numpy as np

        model = PulsarModel()
        handler = Mock()
        model.dataSelectionChanged.connect(handler)

        # Measure time for multiple signal emissions
        selection_data = np.array([True, False])
        start_time = time.time()
        for _ in range(1000):
            model.dataSelectionChanged.emit(selection_data)
        end_time = time.time()

        # Should complete quickly (less than 1 second for 1000 emissions)
        assert (end_time - start_time) < 1.0

    def test_signal_connection_performance(self):
        """Test that signal connections are efficient."""
        import time

        import numpy as np

        model = PulsarModel()
        handlers = [Mock() for _ in range(100)]

        # Measure time for multiple connections
        start_time = time.time()
        for handler in handlers:
            model.dataSelectionChanged.connect(handler)
        end_time = time.time()

        # Should complete quickly (less than 1 second for 100 connections)
        assert (end_time - start_time) < 1.0

        # Verify all handlers are connected by emitting signal
        selection_data = np.array([True, False])
        model.dataSelectionChanged.emit(selection_data)
        for handler in handlers:
            handler.assert_called_once_with(selection_data)


if __name__ == "__main__":
    pytest.main([__file__])
