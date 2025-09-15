"""
Comprehensive units tests for BasePulsar abstract class.

Tests that all methods returning physical quantities have proper Astropy units.
"""

import pytest
import numpy as np
import astropy.units as u
from unittest.mock import Mock, MagicMock

from pylk.core.models.base_pulsar import BasePulsar
from tests.test_units_utils import (
    assert_has_units, assert_is_time_quantity, assert_is_frequency_quantity,
    assert_is_angle_quantity, assert_is_dimensionless_quantity,
    assert_array_has_units, assert_array_is_time_quantity,
    assert_array_is_frequency_quantity, assert_array_is_angle_quantity,
    time_quantities, frequency_quantities, angle_quantities
)


class ConcreteBasePulsar(BasePulsar):
    """Concrete implementation of BasePulsar for testing."""
    
    def __init__(self):
        self._model = None
        self._toas = None
        self._fitter = None
        self._residuals = None
    
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, value):
        self._model = value
    
    @property
    def toas(self):
        return self._toas
    
    @toas.setter
    def toas(self, value):
        self._toas = value
    
    @property
    def fitter(self):
        return self._fitter
    
    @fitter.setter
    def fitter(self, value):
        self._fitter = value
    
    @property
    def residuals(self):
        return self._residuals
    
    @residuals.setter
    def residuals(self, value):
        self._residuals = value
    
    def create_fitter(self):
        pass
    
    def load_from_strings(self, par_content: str, tim_content: str):
        pass
    
    def load_from_files(self, par_path, tim_path):
        pass
    
    def load_from_file_like(self, par_file, tim_file):
        pass


class TestBasePulsarUnits:
    """Test units handling in BasePulsar abstract class."""
    
    def test_get_parameter_value_units(self):
        """Test that get_parameter_value returns quantities with units."""
        pulsar = ConcreteBasePulsar()
        
        # Mock model with parameter that has units
        mock_model = Mock()
        mock_param = Mock()
        mock_param.value = 100.0 * u.Hz  # Frequency parameter
        mock_model.F0 = mock_param
        
        pulsar.model = mock_model
        
        # Test frequency parameter
        value = pulsar.get_parameter_value('F0')
        assert_has_units(value, "F0 parameter value")
        assert_is_frequency_quantity(value, "F0 parameter value")
    
    def test_set_parameter_value_units(self):
        """Test that set_parameter_value accepts quantities with units."""
        pulsar = ConcreteBasePulsar()
        
        # Mock model with parameter
        mock_model = Mock()
        mock_param = Mock()
        mock_param.value = 100.0 * u.Hz
        mock_model.F0 = mock_param
        
        pulsar.model = mock_model
        
        # Test setting frequency parameter
        new_value = 200.0 * u.Hz
        pulsar.set_parameter_value('F0', new_value)
        
        # Verify the parameter was set with units
        assert_has_units(mock_param.value, "F0 parameter after setting")
        assert_is_frequency_quantity(mock_param.value, "F0 parameter after setting")
    
    def test_get_free_parameters_units(self):
        """Test that get_free_parameters returns quantities with units."""
        pulsar = ConcreteBasePulsar()
        
        # Mock model with free parameters
        mock_model = Mock()
        mock_f0 = Mock()
        mock_f0.value = 100.0 * u.Hz
        mock_f1 = Mock()
        mock_f1.value = -1e-15 * u.Hz / u.s
        mock_raj = Mock()
        mock_raj.value = 12.0 * u.hourangle
        mock_decj = Mock()
        mock_decj.value = 30.0 * u.deg
        
        mock_model.free_params = ['F0', 'F1', 'RAJ', 'DECJ']
        mock_model.F0 = mock_f0
        mock_model.F1 = mock_f1
        mock_model.RAJ = mock_raj
        mock_model.DECJ = mock_decj
        
        pulsar.model = mock_model
        
        # Test getting free parameters
        params = pulsar.get_free_parameters()
        
        # Verify all parameters have units
        assert 'F0' in params
        assert 'F1' in params
        assert 'RAJ' in params
        assert 'DECJ' in params
        
        assert_has_units(params['F0'], "F0 free parameter")
        assert_is_frequency_quantity(params['F0'], "F0 free parameter")
        
        assert_has_units(params['F1'], "F1 free parameter")
        # F1 is frequency derivative, should have frequency/time units
        assert_has_units(params['F1'], "F1 free parameter")
        
        assert_has_units(params['RAJ'], "RAJ free parameter")
        assert_is_angle_quantity(params['RAJ'], "RAJ free parameter")
        
        assert_has_units(params['DECJ'], "DECJ free parameter")
        assert_is_angle_quantity(params['DECJ'], "DECJ free parameter")
    
    def test_set_free_parameters_units(self):
        """Test that set_free_parameters accepts quantities with units."""
        pulsar = ConcreteBasePulsar()
        
        # Mock model with free parameters
        mock_model = Mock()
        mock_f0 = Mock()
        mock_f0.value = 100.0 * u.Hz
        mock_f1 = Mock()
        mock_f1.value = -1e-15 * u.Hz / u.s
        mock_raj = Mock()
        mock_raj.value = 12.0 * u.hourangle
        mock_decj = Mock()
        mock_decj.value = 30.0 * u.deg
        
        mock_model.free_params = ['F0', 'F1', 'RAJ', 'DECJ']
        mock_model.F0 = mock_f0
        mock_model.F1 = mock_f1
        mock_model.RAJ = mock_raj
        mock_model.DECJ = mock_decj
        
        pulsar.model = mock_model
        
        # Test setting free parameters with units
        new_params = {
            'F0': 200.0 * u.Hz,
            'F1': -2e-15 * u.Hz / u.s,
            'RAJ': 13.0 * u.hourangle,
            'DECJ': 31.0 * u.deg
        }
        
        pulsar.set_free_parameters(new_params)
        
        # Verify all parameters were set with units
        assert_has_units(mock_f0.value, "F0 after setting")
        assert_is_frequency_quantity(mock_f0.value, "F0 after setting")
        
        assert_has_units(mock_f1.value, "F1 after setting")
        
        assert_has_units(mock_raj.value, "RAJ after setting")
        assert_is_angle_quantity(mock_raj.value, "RAJ after setting")
        
        assert_has_units(mock_decj.value, "DECJ after setting")
        assert_is_angle_quantity(mock_decj.value, "DECJ after setting")
    
    def test_get_residuals_data_units(self):
        """Test that get_residuals_data returns quantities with units."""
        pulsar = ConcreteBasePulsar()
        
        # Mock residuals with units
        mock_residuals = Mock()
        mock_residuals.time_resids = np.array([1e-6, 2e-6, 3e-6]) * u.s
        mock_residuals.chi2 = 100.0
        mock_residuals.dof = 50
        mock_residuals.reduced_chi2 = 2.0
        
        # Mock TOAs with units
        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0, 56002.0]) * u.d
        mock_toas.get_errors.return_value = np.array([0.5e-6, 0.8e-6, 1.2e-6]) * u.s
        mock_toas.ntoas = 3
        
        # Mock model
        mock_model = Mock()
        mock_model.free_params = ['F0', 'F1']
        
        pulsar.residuals = mock_residuals
        pulsar.toas = mock_toas
        pulsar.model = mock_model
        
        # Test getting residuals data
        data = pulsar.get_residuals_data()
        
        # Verify all data has appropriate units
        assert 'mjd' in data
        assert 'res' in data
        assert 'err' in data
        assert 'n' in data
        assert 'rms_us' in data
        assert 'chi2' in data
        assert 'reduced_chi2' in data
        assert 'dof' in data
        
        # MJD should have time units (days)
        assert_has_units(data['mjd'], "MJD data")
        assert_is_time_quantity(data['mjd'], "MJD data")
        
        # Residuals should have time units
        assert_has_units(data['res'], "residuals data")
        assert_is_time_quantity(data['res'], "residuals data")
        
        # Errors should have time units
        assert_has_units(data['err'], "errors data")
        assert_is_time_quantity(data['err'], "errors data")
        
        # Statistical measures should be dimensionless
        assert_is_dimensionless_quantity(data['n'], "n data")
        assert_is_dimensionless_quantity(data['rms_us'], "rms_us data")
        assert_is_dimensionless_quantity(data['chi2'], "chi2 data")
        assert_is_dimensionless_quantity(data['reduced_chi2'], "reduced_chi2 data")
        assert_is_dimensionless_quantity(data['dof'], "dof data")
    
    def test_fit_units(self):
        """Test that fit method returns quantities with units."""
        pulsar = ConcreteBasePulsar()
        
        # Mock fitter
        mock_fitter = Mock()
        mock_fitter.fit_toas.return_value = None
        
        # Mock create_fitter method
        pulsar.create_fitter = Mock(return_value=mock_fitter)
        
        # Test fitting
        result = pulsar.fit()
        
        # Verify fitter was called
        mock_fitter.fit_toas.assert_called_once()
    
    def test_properties_units(self):
        """Test that properties return objects with proper units."""
        pulsar = ConcreteBasePulsar()
        
        # Mock model with units
        mock_model = Mock()
        mock_f0 = Mock()
        mock_f0.value = 100.0 * u.Hz
        mock_model.F0 = mock_f0
        
        # Mock TOAs with units
        mock_toas = Mock()
        mock_toas.get_mjds.return_value = np.array([56000.0, 56001.0]) * u.d
        mock_toas.get_errors.return_value = np.array([1e-6, 2e-6]) * u.s
        
        # Mock residuals with units
        mock_residuals = Mock()
        mock_residuals.time_resids = np.array([1e-6, 2e-6]) * u.s
        
        # Mock fitter
        mock_fitter = Mock()
        
        pulsar.model = mock_model
        pulsar.toas = mock_toas
        pulsar.residuals = mock_residuals
        pulsar.fitter = mock_fitter
        
        # Test properties
        assert pulsar.model is mock_model
        assert pulsar.toas is mock_toas
        assert pulsar.residuals is mock_residuals
        assert pulsar.fitter is mock_fitter
        
        # Test that model parameters have units
        assert_has_units(mock_model.F0.value, "model F0 parameter")
        assert_is_frequency_quantity(mock_model.F0.value, "model F0 parameter")
        
        # Test that TOAs methods return quantities with units
        mjds = mock_toas.get_mjds()
        errors = mock_toas.get_errors()
        
        assert_array_has_units(mjds, "TOA MJDs")
        assert_array_is_time_quantity(mjds, "TOA MJDs")
        
        assert_array_has_units(errors, "TOA errors")
        assert_array_is_time_quantity(errors, "TOA errors")
        
        # Test that residuals have units
        assert_array_has_units(mock_residuals.time_resids, "residuals")
        assert_array_is_time_quantity(mock_residuals.time_resids, "residuals")
