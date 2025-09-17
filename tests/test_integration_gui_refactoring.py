"""Integration tests for GUI refactoring clean architecture implementation.

This module tests complete workflows to ensure the refactored GUI components
work together correctly and maintain all existing functionality.
"""

from unittest.mock import Mock, patch

import numpy as np
import pytest
from PyQt6.QtWidgets import QApplication

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.widgets.main_window import MainWindow


class TestIntegrationGUIRefactoring:
    """Integration tests for GUI refactoring implementation."""

    @pytest.fixture(autouse=True)
    def setup_qt_app(self):
        """Ensure QApplication exists for MainWindow tests."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        yield app

    def test_complete_plot_update_workflow(self):
        """Test complete plot update workflow from parameter change to display."""
        window = MainWindow()
        
        # Mock model and project controller
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model._selected_mask = None
        
        # Mock get_current_residuals to return test data
        model.get_current_residuals.return_value = {
            "mjd": np.array([50000.0, 50001.0, 50002.0]),
            "res": np.array([0.1, 0.2, 0.3]),
            "err": np.array([0.01, 0.02, 0.03]),
            "type": "prefit",
            "n": 3,
            "rms_us": 0.0,
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test complete workflow
        window._update_plot(use_postfit=False)
        
        # Verify model method was called
        model.get_current_residuals.assert_called_once()
        
        # Verify canvas was updated
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert call_args["type"] == "prefit"
        assert call_args["n"] == 3

    def test_fit_completion_triggers_plot_update(self):
        """Test that fit completion triggers plot updates with postfit residuals."""
        window = MainWindow()
        
        # Mock model and project controller
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = True
        model._selected_mask = None
        
        # Mock postfit residuals
        model.get_postfit_residuals.return_value = {
            "mjd": np.array([50000.0, 50001.0, 50002.0]),
            "res": np.array([0.05, 0.15, 0.25]),
            "err": np.array([0.01, 0.02, 0.03]),
            "type": "postfit",
            "n": 3,
            "rms_us": 0.0,
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test fit completion workflow
        window._update_plot(use_postfit=True)
        
        # Verify postfit method was called
        model.get_postfit_residuals.assert_called_once()
        
        # Verify canvas was updated with postfit data
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert call_args["type"] == "postfit"
        assert call_args["n"] == 3

    def test_astrometric_parameter_handling_integration(self):
        """Test astrometric parameter handling in complete workflow."""
        window = MainWindow()
        
        # Mock model with astrometric parameters
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.free_params = ["PMRA", "F0"]
        model._pulsar.model.PEPOCH = Mock()
        model._pulsar.model.PEPOCH.quantity = Mock()
        model._pulsar.model.PEPOCH.quantity.value = 50000.0
        model._pulsar.model.PEPOCH.units = "d"
        
        # Mock project controller
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test astrometric parameter change
        with patch.object(window, '_ensure_posepoch_for_astrometry') as mock_astrometric:
            window._on_parameter_changed("PMRA", True)
            
            # Verify astrometric method was called
            mock_astrometric.assert_called_once_with(model)

    def test_epoch_parameter_integration(self):
        """Test integration of POSEPOCH, PEPOCH, and DMEPOCH parameters."""
        window = MainWindow()
        
        # Mock model with various epoch parameters
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.free_params = ["PMRA", "PMDEC", "PX"]
        model._pulsar.model.PEPOCH = Mock()
        model._pulsar.model.PEPOCH.quantity = Mock()
        model._pulsar.model.PEPOCH.quantity.value = 50000.0
        model._pulsar.model.PEPOCH.units = "d"
        
        # Mock project controller
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Test different astrometric parameters
        astrometric_params = ["PMRA", "PMDEC", "PX"]
        
        for param in astrometric_params:
            with patch.object(window, '_ensure_posepoch_for_astrometry') as mock_astrometric:
                window._on_parameter_changed(param, True)
                mock_astrometric.assert_called_once_with(model)

    def test_residual_data_source_selection_integration(self):
        """Test integration of residual data source selection logic."""
        window = MainWindow()
        
        # Mock model and project controller
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = True
        model._selected_mask = None
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test intelligent residual selection (fitted model)
        model.get_current_residuals.return_value = {
            "mjd": np.array([50000.0, 50001.0]),
            "res": np.array([0.1, 0.2]),
            "err": np.array([0.01, 0.02]),
            "type": "postfit",
            "n": 2,
            "rms_us": 0.0,
        }
        
        window._update_plot(use_postfit=False)
        
        # Verify get_current_residuals was called (intelligent selection)
        model.get_current_residuals.assert_called_once()
        
        # Verify canvas received postfit data
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert call_args["type"] == "postfit"

    def test_error_handling_integration(self):
        """Test error handling in complete workflows."""
        window = MainWindow()
        
        # Mock model that raises exceptions
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model.get_current_residuals.side_effect = Exception("Test error")
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test error handling
        with patch("pylk.gui.qt.widgets.main_window.logger") as mock_logger:
            window._update_plot(use_postfit=False)
            
            # Verify error was logged
            mock_logger.error.assert_called_once()
            
            # Verify canvas was not updated
            canvas.on_residuals_changed.assert_not_called()

    def test_selection_mask_integration(self):
        """Test integration of selection mask with plot updates."""
        window = MainWindow()
        
        # Mock model with selection mask
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model._selected_mask = np.array([True, False, True])
        
        model.get_current_residuals.return_value = {
            "mjd": np.array([50000.0, 50001.0, 50002.0]),
            "res": np.array([0.1, 0.2, 0.3]),
            "err": np.array([0.01, 0.02, 0.03]),
            "type": "prefit",
            "n": 3,
            "rms_us": 0.0,
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test plot update with selection
        window._update_plot(use_postfit=False)
        
        # Verify both plot update and selection update were called
        canvas.on_residuals_changed.assert_called_once()
        canvas._update_plot_with_selection.assert_called_once()
        
        # Verify selection update was called with correct arguments
        selection_call = canvas._update_plot_with_selection.call_args
        assert np.array_equal(selection_call[0][0], model._selected_mask)
        assert selection_call[0][1] == model.get_current_residuals.return_value

    def test_units_preservation_integration(self):
        """Test units preservation throughout complete workflow."""
        from astropy import units as u
        
        window = MainWindow()
        
        # Mock model with units
        model = Mock()
        model._pulsar = Mock()
        model.is_fitted = False
        model._selected_mask = None
        
        # Mock residuals with units
        residuals_data = {
            "mjd": np.array([50000.0, 50001.0]) * u.d,
            "res": np.array([0.1, 0.2]) * u.us,
            "err": np.array([0.01, 0.02]) * u.us,
            "type": "prefit",
            "n": 2,
            "rms_us": 0.0,
        }
        
        model.get_current_residuals.return_value = residuals_data
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test plot update
        window._update_plot(use_postfit=False)
        
        # Verify units are preserved in residuals data
        assert hasattr(residuals_data["mjd"], "unit")
        assert hasattr(residuals_data["res"], "unit")
        assert hasattr(residuals_data["err"], "unit")
        
        # Verify canvas received data with units
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert hasattr(call_args["mjd"], "unit")
        assert hasattr(call_args["res"], "unit")
        assert hasattr(call_args["err"], "unit")

    def test_state_transition_integration(self):
        """Test integration of state transitions (fitted/unfitted)."""
        window = MainWindow()
        
        # Mock model and project controller
        model = Mock()
        model._pulsar = Mock()
        model._selected_mask = None
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test unfitted state
        model.is_fitted = False
        model.get_current_residuals.return_value = {
            "mjd": np.array([50000.0, 50001.0]),
            "res": np.array([0.1, 0.2]),
            "err": np.array([0.01, 0.02]),
            "type": "prefit",
            "n": 2,
            "rms_us": 0.0,
        }
        
        window._update_plot(use_postfit=False)
        model.get_current_residuals.assert_called_once()
        
        # Reset mock
        model.reset_mock()
        
        # Test fitted state
        model.is_fitted = True
        model.get_current_residuals.return_value = {
            "mjd": np.array([50000.0, 50001.0]),
            "res": np.array([0.05, 0.15]),
            "err": np.array([0.01, 0.02]),
            "type": "postfit",
            "n": 2,
            "rms_us": 0.0,
        }
        
        window._update_plot(use_postfit=False)
        model.get_current_residuals.assert_called_once()
        
        # Verify canvas was updated both times
        assert canvas.on_residuals_changed.call_count == 2

    def test_complete_workflow_with_real_model(self):
        """Test complete workflow with real PulsarModel instance."""
        window = MainWindow()
        
        # Create real model instance
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Mock project controller
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test complete workflow with real model
        window._update_plot(use_postfit=False)
        
        # Verify canvas was updated
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        
        # Verify data structure
        assert "mjd" in call_args
        assert "res" in call_args
        assert "err" in call_args
        assert "type" in call_args
        assert "n" in call_args
        assert "rms_us" in call_args
        
        # Verify units are preserved
        assert hasattr(call_args["mjd"], "unit")
        assert hasattr(call_args["res"], "unit")
        assert hasattr(call_args["err"], "unit")
