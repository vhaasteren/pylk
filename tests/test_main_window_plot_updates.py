"""Tests for MainWindow plot update functionality.

This module tests the unified plot update logic and ensures that
plot updates work correctly with both prefit and postfit residuals.
"""

from unittest.mock import Mock, patch

import numpy as np
import pytest
from astropy import units as u
from PyQt6.QtWidgets import QApplication

from pylk.gui.qt.widgets.main_window import MainWindow


class TestMainWindowPlotUpdates:
    """Test suite for MainWindow plot update methods."""

    @pytest.fixture(autouse=True)
    def setup_qt_app(self):
        """Ensure QApplication exists for MainWindow tests."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        yield app

    def test_update_plot_with_prefit_residuals(self):
        """Test plot update with prefit residuals."""
        window = MainWindow()
        
        # Mock model and canvas
        model = Mock()
        model.is_fitted = False
        model.get_prefit_residuals.return_value = {
            'mjd': np.array([50000.0, 50001.0]),
            'res': np.array([0.1, 0.2]),
            'err': np.array([0.01, 0.02]),
            'type': 'prefit',
            'n': 2,
            'rms_us': 0.0
        }
        
        canvas = Mock()
        window.canvas = canvas
        
        # Mock project controller
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Test _update_plot(use_postfit=False)
        window._update_plot(use_postfit=False)
        
        # Verify canvas received data
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert call_args['type'] == 'prefit'
        
    def test_update_plot_with_postfit_residuals(self):
        """Test plot update with postfit residuals."""
        window = MainWindow()
        
        # Mock fitted model and canvas
        model = Mock()
        model.is_fitted = True
        model.get_postfit_residuals.return_value = {
            'mjd': np.array([50000.0, 50001.0]),
            'res': np.array([0.05, 0.15]),
            'err': np.array([0.01, 0.02]),
            'type': 'postfit',
            'n': 2,
            'rms_us': 0.0
        }
        
        canvas = Mock()
        window.canvas = canvas
        
        # Mock project controller
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Test _update_plot(use_postfit=True)
        window._update_plot(use_postfit=True)
        
        # Verify canvas received postfit data
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert call_args['type'] == 'postfit'
        
    def test_update_plot_with_selection(self):
        """Test plot update with selection mask."""
        window = MainWindow()
        
        # Mock model with selection mask
        model = Mock()
        model.is_fitted = False
        model._selected_mask = np.array([True, False, True])
        model.get_prefit_residuals.return_value = {
            'mjd': np.array([50000.0, 50001.0, 50002.0]),
            'res': np.array([0.1, 0.2, 0.3]),
            'err': np.array([0.01, 0.02, 0.03]),
            'type': 'prefit',
            'n': 3,
            'rms_us': 0.0
        }
        
        canvas = Mock()
        window.canvas = canvas
        
        # Mock project controller
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Test _update_plot with selection
        window._update_plot(use_postfit=False)
        
        # Verify both plot update and selection update were called
        canvas.on_residuals_changed.assert_called_once()
        canvas._update_plot_with_selection.assert_called_once()
        
        # Verify selection update was called with correct arguments
        selection_call = canvas._update_plot_with_selection.call_args
        assert np.array_equal(selection_call[0][0], model._selected_mask)
        assert selection_call[0][1] == model.get_prefit_residuals.return_value
        
    def test_update_plot_error_handling(self):
        """Test plot update error handling."""
        window = MainWindow()
        
        # Mock model that raises exceptions
        model = Mock()
        model.is_fitted = False
        model.get_prefit_residuals.side_effect = Exception("Test error")
        
        canvas = Mock()
        window.canvas = canvas
        
        # Mock project controller
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # Test _update_plot error handling
        with patch('pylk.gui.qt.widgets.main_window.logger') as mock_logger:
            window._update_plot(use_postfit=False)
            
            # Verify error was logged
            mock_logger.error.assert_called_once()
            error_call = mock_logger.error.call_args[0][0]
            assert "Failed to update plot: Test error" in error_call
            
        # Verify canvas was not called due to error
        canvas.on_residuals_changed.assert_not_called()
        
    def test_units_preservation_in_plot_updates(self):
        """Test that plot updates preserve units throughout pipeline."""
        window = MainWindow()
        model = Mock()
        
        # Mock residuals with units
        residuals_data = {
            'mjd': np.array([50000.0, 50001.0]) * u.d,
            'res': np.array([0.1, 0.2]) * u.us,
            'err': np.array([0.01, 0.02]) * u.us,
            'type': 'prefit',
            'n': 2,
            'rms_us': 0.0
        }
        
        model.get_prefit_residuals.return_value = residuals_data
        model.is_fitted = False
        window._project_controller = Mock()
        window._project_controller.is_active.return_value = True
        window._project_controller._model = model
        
        # Mock canvas
        canvas = Mock()
        window.canvas = canvas
        
        # Test plot update
        window._update_plot(use_postfit=False)
        
        # Verify units are preserved in residuals data
        assert hasattr(residuals_data['mjd'], 'unit')
        assert hasattr(residuals_data['res'], 'unit')
        assert hasattr(residuals_data['err'], 'unit')
        
        # Verify canvas received data with units
        canvas.on_residuals_changed.assert_called_once()
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert hasattr(call_args['mjd'], 'unit')
        assert hasattr(call_args['res'], 'unit')
        assert hasattr(call_args['err'], 'unit')
        
    def test_units_preservation_with_postfit_residuals(self):
        """Test units preservation with postfit residuals."""
        window = MainWindow()
        model = Mock()
        
        # Mock postfit residuals with units
        postfit_data = {
            'mjd': np.array([50000.0, 50001.0]) * u.d,
            'res': np.array([0.05, 0.15]) * u.us,
            'err': np.array([0.01, 0.02]) * u.us,
            'type': 'postfit',
            'n': 2,
            'rms_us': 0.0
        }
        
        model.get_postfit_residuals.return_value = postfit_data
        model.is_fitted = True
        window._project_controller = Mock()
        window._project_controller.is_active.return_value = True
        window._project_controller._model = model
        
        canvas = Mock()
        window.canvas = canvas
        
        # Test plot update with postfit
        window._update_plot(use_postfit=True)
        
        # Verify units are preserved
        call_args = canvas.on_residuals_changed.call_args[0][0]
        assert hasattr(call_args['mjd'], 'unit')
        assert hasattr(call_args['res'], 'unit')
        assert hasattr(call_args['err'], 'unit')
        
    def test_update_plot_after_fit_calls_unified_method(self):
        """Test that _update_plot_after_fit calls the unified method correctly."""
        window = MainWindow()
        
        with patch.object(window, '_update_plot') as mock_update_plot:
            window._update_plot_after_fit()
            mock_update_plot.assert_called_once_with(use_postfit=True)
            
    def test_update_plot_after_parameter_change_calls_unified_method(self):
        """Test that _update_plot_after_parameter_change calls the unified method correctly."""
        window = MainWindow()
        
        with patch.object(window, '_update_plot') as mock_update_plot:
            window._update_plot_after_parameter_change()
            mock_update_plot.assert_called_once_with(use_postfit=False)
            
    def test_update_plot_inactive_project_controller(self):
        """Test that _update_plot returns early for inactive project controller."""
        window = MainWindow()
        
        # Mock inactive project controller
        project_controller = Mock()
        project_controller.is_active.return_value = False
        window._project_controller = project_controller
        
        canvas = Mock()
        window.canvas = canvas
        
        # Test _update_plot with inactive controller
        window._update_plot(use_postfit=False)
        
        # Verify canvas was not called
        canvas.on_residuals_changed.assert_not_called()
        
    def test_update_plot_no_pulsar_model(self):
        """Test that _update_plot returns early when no pulsar model is available."""
        window = MainWindow()
        
        # Mock model without pulsar
        model = Mock()
        model._pulsar = None
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        canvas = Mock()
        window.canvas = canvas
        
        # Test _update_plot with no pulsar
        window._update_plot(use_postfit=False)
        
        # Verify canvas was not called
        canvas.on_residuals_changed.assert_not_called()
        
    def test_update_plot_no_canvas(self):
        """Test that _update_plot handles missing canvas gracefully."""
        window = MainWindow()
        
        # Mock model
        model = Mock()
        model.is_fitted = False
        model.get_prefit_residuals.return_value = {
            'mjd': np.array([50000.0]),
            'res': np.array([0.1]),
            'err': np.array([0.01]),
            'type': 'prefit',
            'n': 1,
            'rms_us': 0.0
        }
        
        project_controller = Mock()
        project_controller.is_active.return_value = True
        project_controller._model = model
        window._project_controller = project_controller
        
        # No canvas set
        window.canvas = None
        
        # Test _update_plot with no canvas - should not raise exception
        window._update_plot(use_postfit=False)
        
        # Should complete without error
        assert True  # Test passes if no exception is raised
