"""Tests for ProjectController fitting integration.

This test file implements the test-first development approach for ProjectController
fitting integration. All tests are written BEFORE implementation and should initially fail (Red phase).
"""

import pytest
from unittest.mock import Mock, patch
from io import StringIO

from pylk.core.controllers.project import ProjectController
from pylk.core.models.pulsar import PulsarModel


class TestProjectControllerFittingIntegration:
    """Test ProjectController fitting integration with PulsarModel."""

    def test_perform_fit_basic(self, qtbot) -> None:
        """Test basic perform_fit functionality."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget, so we can't add it to qtbot
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Test fitting
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Should not raise any errors
        assert True

    def test_perform_fit_with_signals(self, qtbot) -> None:
        """Test that perform_fit emits appropriate signals."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Track signal emissions
        signals_emitted = {
            "fitStarted": False,
            "fitCompleted": False,
            "fitFailed": False,
            "parametersChanged": False,
            "statisticsUpdated": False
        }
        
        def on_fit_started():
            signals_emitted["fitStarted"] = True
        
        def on_fit_completed(results):
            signals_emitted["fitCompleted"] = True
            assert "success" in results
        
        def on_fit_failed(error):
            signals_emitted["fitFailed"] = True
        
        def on_parameters_changed(params):
            signals_emitted["parametersChanged"] = True
        
        def on_statistics_updated(stats):
            signals_emitted["statisticsUpdated"] = True
        
        # Connect signals
        controller.fitStarted.connect(on_fit_started)
        controller.fitCompleted.connect(on_fit_completed)
        controller.fitFailed.connect(on_fit_failed)
        controller.parametersChanged.connect(on_parameters_changed)
        controller.statisticsUpdated.connect(on_statistics_updated)
        
        # Perform fit
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Check that appropriate signals were emitted
        assert signals_emitted["fitStarted"]
        assert signals_emitted["fitCompleted"]
        assert signals_emitted["parametersChanged"]
        assert signals_emitted["statisticsUpdated"]
        assert not signals_emitted["fitFailed"]

    def test_perform_fit_no_active_project(self, qtbot) -> None:
        """Test perform_fit when no active project."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Don't load any project
        
        # Track signal emissions
        fit_failed_emitted = False
        
        def on_fit_failed(error):
            nonlocal fit_failed_emitted
            fit_failed_emitted = True
            assert "No active project" in error
        
        controller.fitFailed.connect(on_fit_failed)
        
        # Attempt to fit
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Should emit fitFailed signal
        assert fit_failed_emitted

    def test_perform_fit_error_handling(self, qtbot) -> None:
        """Test error handling in perform_fit."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Track signal emissions
        fit_failed_emitted = False
        error_message = ""
        
        def on_fit_failed(error):
            nonlocal fit_failed_emitted, error_message
            fit_failed_emitted = True
            error_message = error
        
        controller.fitFailed.connect(on_fit_failed)
        
        # Test with invalid parameters
        controller.perform_fit(["INVALID_PARAM"], {"fitter": "GLSFitter"})
        
        # Should emit fitFailed signal
        assert fit_failed_emitted
        assert "Invalid parameter" in error_message

    def test_perform_refit(self, qtbot) -> None:
        """Test perform_refit functionality."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Perform initial fit
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Perform refit
        controller.perform_refit()
        
        # Should not raise any errors
        assert True

    def test_perform_refit_no_fit(self, qtbot) -> None:
        """Test perform_refit when no fit has been performed."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project but don't fit
        
        # Track signal emissions
        fit_failed_emitted = False
        
        def on_fit_failed(error):
            nonlocal fit_failed_emitted
            fit_failed_emitted = True
            assert "No fit to refit" in error
        
        controller.fitFailed.connect(on_fit_failed)
        
        # Attempt to refit
        controller.perform_refit()
        
        # Should emit fitFailed signal
        assert fit_failed_emitted

    def test_revert_fit(self, qtbot) -> None:
        """Test revert_fit functionality."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Perform fit
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Revert fit
        controller.revert_fit()
        
        # Should not raise any errors
        assert True

    def test_revert_fit_no_fit(self, qtbot) -> None:
        """Test revert_fit when no fit has been performed."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project but don't fit
        
        # Track signal emissions
        fit_failed_emitted = False
        
        def on_fit_failed(error):
            nonlocal fit_failed_emitted
            fit_failed_emitted = True
            assert "No fit to revert" in error
        
        controller.fitFailed.connect(on_fit_failed)
        
        # Attempt to revert
        controller.revert_fit()
        
        # Should emit fitFailed signal
        assert fit_failed_emitted

    def test_reset_fit(self, qtbot) -> None:
        """Test reset_fit functionality."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Perform fit
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Reset fit
        controller.reset_fit()
        
        # Should not raise any errors
        assert True

    def test_reset_fit_no_fit(self, qtbot) -> None:
        """Test reset_fit when no fit has been performed."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project but don't fit
        
        # Track signal emissions
        fit_failed_emitted = False
        
        def on_fit_failed(error):
            nonlocal fit_failed_emitted
            fit_failed_emitted = True
            assert "No fit to reset" in error
        
        controller.fitFailed.connect(on_fit_failed)
        
        # Attempt to reset
        controller.reset_fit()
        
        # Should emit fitFailed signal
        assert fit_failed_emitted

    def test_fitting_workflow_complete(self, qtbot) -> None:
        """Test complete fitting workflow."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Track signal emissions
        signals_emitted = {
            "fitStarted": 0,
            "fitCompleted": 0,
            "fitFailed": 0,
            "parametersChanged": 0,
            "statisticsUpdated": 0
        }
        
        def on_fit_started():
            signals_emitted["fitStarted"] += 1
        
        def on_fit_completed(results):
            signals_emitted["fitCompleted"] += 1
        
        def on_fit_failed(error):
            signals_emitted["fitFailed"] += 1
        
        def on_parameters_changed(params):
            signals_emitted["parametersChanged"] += 1
        
        def on_statistics_updated(stats):
            signals_emitted["statisticsUpdated"] += 1
        
        # Connect signals
        controller.fitStarted.connect(on_fit_started)
        controller.fitCompleted.connect(on_fit_completed)
        controller.fitFailed.connect(on_fit_failed)
        controller.parametersChanged.connect(on_parameters_changed)
        controller.statisticsUpdated.connect(on_statistics_updated)
        
        # Complete workflow
        # 1. Perform fit
        controller.perform_fit(["F0", "F1"], {
            "fitter": "GLSFitter",
            "subtract_mean": True
        })
        
        # 2. Perform refit
        controller.perform_refit()
        
        # 3. Revert fit
        controller.revert_fit()
        
        # 4. Perform fit again
        controller.perform_fit(["F0"], {"fitter": "WLSFitter"})
        
        # 5. Reset fit
        controller.reset_fit()
        
        # Check that signals were emitted appropriately
        assert signals_emitted["fitStarted"] >= 2
        assert signals_emitted["fitCompleted"] >= 2
        assert signals_emitted["parametersChanged"] >= 2
        assert signals_emitted["statisticsUpdated"] >= 2
        assert signals_emitted["fitFailed"] == 0

    def test_fitting_with_different_backends(self, qtbot) -> None:
        """Test fitting with different backends."""
        # Test with mock backend
        controller = ProjectController(default_backend="mock")
        qtbot.addWidget(controller)
        
        model = controller.open_mock_project()
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Test with pint backend (if available)
        if PulsarModel.PINT_AVAILABLE:
            controller_pint = ProjectController(default_backend="pint")
            qtbot.addWidget(controller_pint)
            
            # Load test data
            from pylk.core.test_data.pulsar_test_data import SIMPLE_PULSAR_PAR, SIMPLE_PULSAR_TIM
            par_file = StringIO(SIMPLE_PULSAR_PAR)
            tim_file = StringIO(SIMPLE_PULSAR_TIM)
            model_pint = controller_pint.open_project(par_file, tim_file)
            
            controller_pint.perform_fit(["F0"], {"fitter": "GLSFitter"})
            
            # Both should work
            assert True

    def test_fitting_units_preservation(self, qtbot) -> None:
        """Test that units are preserved throughout ProjectController fitting."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Get initial parameter values with units
        initial_params = model.get_parameter_values()
        for param_name, param_value in initial_params.items():
            assert hasattr(param_value, "unit")
        
        # Perform fit
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Get post-fit parameter values with units
        postfit_params = model.get_parameter_values()
        for param_name, param_value in postfit_params.items():
            assert hasattr(param_value, "unit")
        
        # Units should be preserved
        for param_name in ["F0", "F1"]:
            assert initial_params[param_name].unit == postfit_params[param_name].unit

    def test_fitting_progress_updates(self, qtbot) -> None:
        """Test that fitting progress updates are emitted."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Track progress updates
        progress_updates = []
        
        def on_fit_progress(message):
            progress_updates.append(message)
        
        controller.fitProgress.connect(on_fit_progress)
        
        # Perform fit
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        
        # Check that progress updates were emitted
        assert len(progress_updates) > 0
        assert any("Starting fit" in msg for msg in progress_updates)
        assert any("Fit completed" in msg for msg in progress_updates)

    def test_fitting_with_validation(self, qtbot) -> None:
        """Test fitting with parameter validation."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Test with valid parameters
        controller.perform_fit(["F0", "F1"], {"fitter": "GLSFitter"})
        
        # Test with invalid parameters
        with pytest.raises(ValueError):
            controller.perform_fit(["INVALID_PARAM"], {"fitter": "GLSFitter"})
        
        # Test with invalid fitter
        with pytest.raises(ValueError):
            controller.perform_fit(["F0"], {"fitter": "INVALID_FITTER"})

    def test_fitting_state_management(self, qtbot) -> None:
        """Test fitting state management."""
        controller = ProjectController()
        # ProjectController is QObject, not QWidget
        
        # Load mock project
        model = controller.open_mock_project()
        
        # Initially not fitted
        assert not model.is_fitted
        
        # After fitting, should be fitted
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        assert model.is_fitted
        
        # After revert, should not be fitted
        controller.revert_fit()
        assert not model.is_fitted
        
        # After reset, should not be fitted
        controller.perform_fit(["F0"], {"fitter": "GLSFitter"})
        controller.reset_fit()
        assert not model.is_fitted
