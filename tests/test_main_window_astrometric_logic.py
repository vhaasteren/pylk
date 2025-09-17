"""Tests for MainWindow astrometric parameter handling.

This module tests the astrometric parameter logic that was moved from
PulsarModel to MainWindow to improve separation of concerns.
"""

from unittest.mock import Mock, patch

import pytest
from astropy import units as u
from PyQt6.QtWidgets import QApplication

from pylk.gui.qt.widgets.main_window import MainWindow


class TestMainWindowAstrometricLogic:
    """Test suite for MainWindow astrometric parameter methods."""

    @pytest.fixture(autouse=True)
    def setup_qt_app(self):
        """Ensure QApplication exists for MainWindow tests."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        yield app

    def test_ensure_posepoch_for_astrometry_with_pmra(self):
        """Test POSEPOCH setting when PMRA is free."""
        window = MainWindow()
        
        # Mock model with free PMRA parameter
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        pint_model = model._pulsar.model
        pint_model.free_params = ["PMRA", "F0"]
        pint_model.PEPOCH = Mock()
        pint_model.PEPOCH.quantity = Mock()
        pint_model.PEPOCH.quantity.value = 50000.0
        pint_model.PEPOCH.units = u.d
        
        # Mock POSEPOCH doesn't exist initially
        pint_model.POSEPOCH = Mock()
        pint_model.POSEPOCH.quantity = None
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            with patch.object(pint_model, 'add_param') as mock_add_param:
                window._ensure_posepoch_for_astrometry(model)
                
                # Verify POSEPOCH parameter was created and added
                mock_float_param.assert_called_once()
                mock_add_param.assert_called_once()
                
                # Verify parameter was created with correct values
                call_args = mock_float_param.call_args
                assert call_args[1]['name'] == 'POSEPOCH'
                assert call_args[1]['value'] == 50000.0
                assert call_args[1]['units'] == u.d
                assert call_args[1]['description'] == 'Position epoch'
                assert call_args[1]['frozen'] is True

    def test_ensure_posepoch_for_astrometry_with_pmdec(self):
        """Test POSEPOCH setting when PMDEC is free."""
        window = MainWindow()
        
        # Mock model with free PMDEC parameter
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        pint_model = model._pulsar.model
        pint_model.free_params = ["PMDEC", "F0"]
        pint_model.PEPOCH = Mock()
        pint_model.PEPOCH.quantity = Mock()
        pint_model.PEPOCH.quantity.value = 50001.0
        pint_model.PEPOCH.units = u.d
        
        # Mock POSEPOCH doesn't exist initially
        pint_model.POSEPOCH = Mock()
        pint_model.POSEPOCH.quantity = None
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            with patch.object(pint_model, 'add_param') as mock_add_param:
                window._ensure_posepoch_for_astrometry(model)
                
                # Verify POSEPOCH parameter was created and added
                mock_float_param.assert_called_once()
                mock_add_param.assert_called_once()

    def test_ensure_posepoch_for_astrometry_with_px(self):
        """Test POSEPOCH setting when PX is free."""
        window = MainWindow()
        
        # Mock model with free PX parameter
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        pint_model = model._pulsar.model
        pint_model.free_params = ["PX", "F0"]
        pint_model.PEPOCH = Mock()
        pint_model.PEPOCH.quantity = Mock()
        pint_model.PEPOCH.quantity.value = 50002.0
        pint_model.PEPOCH.units = u.d
        
        # Mock POSEPOCH doesn't exist initially
        pint_model.POSEPOCH = Mock()
        pint_model.POSEPOCH.quantity = None
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            with patch.object(pint_model, 'add_param') as mock_add_param:
                window._ensure_posepoch_for_astrometry(model)
                
                # Verify POSEPOCH parameter was created and added
                mock_float_param.assert_called_once()
                mock_add_param.assert_called_once()

    def test_ensure_posepoch_for_astrometry_no_astrometric(self):
        """Test no POSEPOCH setting when no astrometric parameters are free."""
        window = MainWindow()
        
        # Mock model without free astrometric parameters
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        pint_model = model._pulsar.model
        pint_model.free_params = ["F0", "F1"]  # No astrometric parameters
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            with patch.object(pint_model, 'add_param') as mock_add_param:
                window._ensure_posepoch_for_astrometry(model)
                
                # Verify no POSEPOCH parameter was created
                mock_float_param.assert_not_called()
                mock_add_param.assert_not_called()

    def test_ensure_posepoch_for_astrometry_posepoch_already_exists(self):
        """Test no action when POSEPOCH already exists."""
        window = MainWindow()
        
        # Mock model with existing POSEPOCH
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        pint_model = model._pulsar.model
        pint_model.free_params = ["PMRA", "F0"]
        pint_model.POSEPOCH = Mock()
        pint_model.POSEPOCH.quantity = Mock()  # POSEPOCH already exists
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            with patch.object(pint_model, 'add_param') as mock_add_param:
                window._ensure_posepoch_for_astrometry(model)
                
                # Verify no POSEPOCH parameter was created
                mock_float_param.assert_not_called()
                mock_add_param.assert_not_called()

    def test_ensure_posepoch_for_astrometry_no_pepoch(self):
        """Test no action when PEPOCH is not available."""
        window = MainWindow()
        
        # Mock model without PEPOCH
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        pint_model = model._pulsar.model
        pint_model.free_params = ["PMRA", "F0"]
        pint_model.POSEPOCH = Mock()
        pint_model.POSEPOCH.quantity = None
        
        # No PEPOCH attribute
        delattr(pint_model, 'PEPOCH')
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            with patch.object(pint_model, 'add_param') as mock_add_param:
                window._ensure_posepoch_for_astrometry(model)
                
                # Verify no POSEPOCH parameter was created
                mock_float_param.assert_not_called()
                mock_add_param.assert_not_called()

    def test_ensure_posepoch_for_astrometry_fallback_direct_set(self):
        """Test fallback to direct setting when parameter creation fails."""
        window = MainWindow()
        
        # Mock model with free PMRA parameter
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        pint_model = model._pulsar.model
        pint_model.free_params = ["PMRA", "F0"]
        pint_model.PEPOCH = Mock()
        pint_model.PEPOCH.quantity = Mock()
        pint_model.PEPOCH.quantity.value = 50000.0
        pint_model.PEPOCH.units = u.d
        pint_model.PEPOCH.value = 50000.0
        
        # Mock POSEPOCH doesn't exist initially
        pint_model.POSEPOCH = Mock()
        pint_model.POSEPOCH.quantity = None
        
        with patch('pint.models.parameter.floatParameter', side_effect=Exception("Test error")):
            window._ensure_posepoch_for_astrometry(model)
            
            # Verify fallback to direct setting was used
            assert pint_model.POSEPOCH.value == 50000.0
            assert pint_model.POSEPOCH.frozen is True

    def test_ensure_posepoch_for_astrometry_no_pulsar_model(self):
        """Test early return when no pulsar model is available."""
        window = MainWindow()
        
        # Mock model without pulsar
        model = Mock()
        model._pulsar = None
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            with patch.object(model, 'add_param') as mock_add_param:
                window._ensure_posepoch_for_astrometry(model)
                
                # Verify no POSEPOCH parameter was created
                mock_float_param.assert_not_called()
                mock_add_param.assert_not_called()

    def test_ensure_posepoch_for_astrometry_no_pint_model(self):
        """Test early return when no PINT model is available."""
        window = MainWindow()
        
        # Mock model without PINT model
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = None
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            with patch.object(model, 'add_param') as mock_add_param:
                window._ensure_posepoch_for_astrometry(model)
                
                # Verify no POSEPOCH parameter was created
                mock_float_param.assert_not_called()
                mock_add_param.assert_not_called()

    def test_epoch_parameter_handling(self):
        """Test handling of various epoch parameters (POSEPOCH, PEPOCH, DMEPOCH)."""
        window = MainWindow()
        
        # Mock model with different epoch parameters
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        pint_model = model._pulsar.model
        pint_model.free_params = ["PMRA", "F0"]
        
        # Mock PEPOCH and DMEPOCH exist
        pint_model.PEPOCH = Mock()
        pint_model.PEPOCH.quantity = Mock()
        pint_model.PEPOCH.quantity.value = 50000.0
        pint_model.PEPOCH.units = u.d
        
        # Mock DMEPOCH exists
        pint_model.DMEPOCH = Mock()
        pint_model.DMEPOCH.quantity = Mock()
        pint_model.DMEPOCH.quantity.value = 50001.0
        pint_model.DMEPOCH.units = u.d
        
        # Mock POSEPOCH doesn't exist initially
        pint_model.POSEPOCH = Mock()
        pint_model.POSEPOCH.quantity = None
        
        with patch('pint.models.parameter.floatParameter') as mock_float_param:
            window._ensure_posepoch_for_astrometry(model)
            
            # Verify POSEPOCH was created using PEPOCH value
            mock_float_param.assert_called_once()
            call_args = mock_float_param.call_args
            assert call_args[1]['value'] == 50000.0  # Should use PEPOCH value

    def test_parameter_change_handler_calls_astrometric_method(self):
        """Test that parameter change handler calls astrometric method for PMRA."""
        window = MainWindow()
        
        # Mock project controller and model
        project_controller = Mock()
        project_controller.is_active.return_value = True
        window._project_controller = project_controller
        
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.PMRA = Mock()
        model._pulsar.model.PMRA.frozen = False
        project_controller._model = model
        
        with patch.object(window, '_ensure_posepoch_for_astrometry') as mock_astrometric:
            window._on_parameter_changed("PMRA", True)  # is_checked = True
            
            # Verify astrometric method was called
            mock_astrometric.assert_called_once_with(model)

    def test_parameter_change_handler_calls_astrometric_method_pmdec(self):
        """Test that parameter change handler calls astrometric method for PMDEC."""
        window = MainWindow()
        
        # Mock project controller and model
        project_controller = Mock()
        project_controller.is_active.return_value = True
        window._project_controller = project_controller
        
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.PMDEC = Mock()
        model._pulsar.model.PMDEC.frozen = False
        project_controller._model = model
        
        with patch.object(window, '_ensure_posepoch_for_astrometry') as mock_astrometric:
            window._on_parameter_changed("PMDEC", True)  # is_checked = True
            
            # Verify astrometric method was called
            mock_astrometric.assert_called_once_with(model)

    def test_parameter_change_handler_calls_astrometric_method_px(self):
        """Test that parameter change handler calls astrometric method for PX."""
        window = MainWindow()
        
        # Mock project controller and model
        project_controller = Mock()
        project_controller.is_active.return_value = True
        window._project_controller = project_controller
        
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.PX = Mock()
        model._pulsar.model.PX.frozen = False
        project_controller._model = model
        
        with patch.object(window, '_ensure_posepoch_for_astrometry') as mock_astrometric:
            window._on_parameter_changed("PX", True)  # is_checked = True
            
            # Verify astrometric method was called
            mock_astrometric.assert_called_once_with(model)

    def test_parameter_change_handler_no_astrometric_for_other_params(self):
        """Test that parameter change handler doesn't call astrometric method for non-astrometric parameters."""
        window = MainWindow()
        
        # Mock project controller and model
        project_controller = Mock()
        project_controller.is_active.return_value = True
        window._project_controller = project_controller
        
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.F0 = Mock()
        model._pulsar.model.F0.frozen = False
        project_controller._model = model
        
        with patch.object(window, '_ensure_posepoch_for_astrometry') as mock_astrometric:
            window._on_parameter_changed("F0", True)  # is_checked = True
            
            # Verify astrometric method was not called
            mock_astrometric.assert_not_called()

    def test_parameter_change_handler_no_astrometric_when_unchecked(self):
        """Test that parameter change handler doesn't call astrometric method when parameter is unchecked."""
        window = MainWindow()
        
        # Mock project controller and model
        project_controller = Mock()
        project_controller.is_active.return_value = True
        window._project_controller = project_controller
        
        model = Mock()
        model._pulsar = Mock()
        model._pulsar.model = Mock()
        model._pulsar.model.PMRA = Mock()
        model._pulsar.model.PMRA.frozen = True
        project_controller._model = model
        
        with patch.object(window, '_ensure_posepoch_for_astrometry') as mock_astrometric:
            window._on_parameter_changed("PMRA", False)  # is_checked = False
            
            # Verify astrometric method was not called
            mock_astrometric.assert_not_called()
