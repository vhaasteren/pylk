"""
Comprehensive units tests for MockPulsar class.

Tests that all methods returning physical quantities have proper Astropy units.
"""

import pytest
import numpy as np
import astropy.units as u
from unittest.mock import Mock, MagicMock

from pylk.core.models.mock_pulsar import MockPulsar, MockParameter, MockTimingModel, MockTOAs, MockFitter, MockResiduals
from tests.test_units_utils import (
    assert_has_units, assert_is_time_quantity, assert_is_frequency_quantity,
    assert_is_angle_quantity, assert_is_dimensionless_quantity,
    assert_array_has_units, assert_array_is_time_quantity,
    assert_array_is_frequency_quantity, assert_array_is_angle_quantity,
    time_quantities, frequency_quantities, angle_quantities
)


class TestMockPulsarUnits:
    """Test units handling in MockPulsar class."""
    
    def test_initialization_units(self):
        """Test that MockPulsar initialization creates quantities with units."""
        pulsar = MockPulsar(complexity='simple', n_toas=5)
        
        # Verify model parameters have units
        assert_has_units(pulsar.model.F0.value, "model F0")
        assert_is_frequency_quantity(pulsar.model.F0.value, "model F0")
        
        assert_has_units(pulsar.model.F1.value, "model F1")
        
        assert_has_units(pulsar.model.RAJ.value, "model RAJ")
        assert_is_angle_quantity(pulsar.model.RAJ.value, "model RAJ")
        
        assert_has_units(pulsar.model.DECJ.value, "model DECJ")
        assert_is_angle_quantity(pulsar.model.DECJ.value, "model DECJ")
        
        # Verify TOAs have units
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs
        
        assert_array_has_units(mjds, "TOA MJDs")
        assert_array_is_time_quantity(mjds, "TOA MJDs")
        
        assert_array_has_units(errors, "TOA errors")
        assert_array_is_time_quantity(errors, "TOA errors")
        
        assert_array_has_units(freqs, "TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies")
        
        # Verify residuals have units
        residuals = pulsar.residuals.time_resids
        assert_array_has_units(residuals, "residuals")
        assert_array_is_time_quantity(residuals, "residuals")
    
    def test_properties_units(self):
        """Test that MockPulsar properties return objects with units."""
        pulsar = MockPulsar(complexity='simple', n_toas=3)
        
        # Test model property
        model = pulsar.model
        assert_has_units(model.F0.value, "model F0")
        assert_is_frequency_quantity(model.F0.value, "model F0")
        
        assert_has_units(model.RAJ.value, "model RAJ")
        assert_is_angle_quantity(model.RAJ.value, "model RAJ")
        
        # Test toas property
        toas = pulsar.toas
        mjds = toas.get_mjds()
        errors = toas.get_errors()
        freqs = toas.freqs
        
        assert_array_has_units(mjds, "TOA MJDs")
        assert_array_is_time_quantity(mjds, "TOA MJDs")
        
        assert_array_has_units(errors, "TOA errors")
        assert_array_is_time_quantity(errors, "TOA errors")
        
        assert_array_has_units(freqs, "TOA frequencies")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies")
        
        # Test residuals property
        residuals = pulsar.residuals
        time_resids = residuals.time_resids
        phase_resids = residuals.phase_resids
        
        assert_array_has_units(time_resids, "time residuals")
        assert_array_is_time_quantity(time_resids, "time residuals")
        
        assert_array_has_units(phase_resids, "phase residuals")
        assert_is_dimensionless_quantity(phase_resids, "phase residuals")
        
        # Test fitter property
        fitter = pulsar.fitter
        assert fitter is not None
    
    def test_get_parameter_value_units(self):
        """Test that get_parameter_value returns quantities with units."""
        pulsar = MockPulsar(complexity='simple', n_toas=3)
        
        # Test frequency parameter
        f0_value = pulsar.get_parameter_value('F0')
        assert_has_units(f0_value, "F0 parameter")
        assert_is_frequency_quantity(f0_value, "F0 parameter")
        
        # Test frequency derivative parameter
        f1_value = pulsar.get_parameter_value('F1')
        assert_has_units(f1_value, "F1 parameter")
        
        # Test angle parameters
        raj_value = pulsar.get_parameter_value('RAJ')
        assert_has_units(raj_value, "RAJ parameter")
        assert_is_angle_quantity(raj_value, "RAJ parameter")
        
        decj_value = pulsar.get_parameter_value('DECJ')
        assert_has_units(decj_value, "DECJ parameter")
        assert_is_angle_quantity(decj_value, "DECJ parameter")
    
    def test_set_parameter_value_units(self):
        """Test that set_parameter_value accepts quantities with units."""
        pulsar = MockPulsar(complexity='simple', n_toas=3)
        
        # Test setting frequency parameter with units
        new_f0 = 200.0 * u.Hz
        pulsar.set_parameter_value('F0', new_f0)
        
        # Verify parameter was set with units
        assert_has_units(pulsar.model.F0.value, "F0 after setting")
        assert_is_frequency_quantity(pulsar.model.F0.value, "F0 after setting")
        assert pulsar.model.F0.value == new_f0
        
        # Test setting angle parameter with units
        new_raj = 13.0 * u.hourangle
        pulsar.set_parameter_value('RAJ', new_raj)
        
        # Verify parameter was set with units
        assert_has_units(pulsar.model.RAJ.value, "RAJ after setting")
        assert_is_angle_quantity(pulsar.model.RAJ.value, "RAJ after setting")
        assert pulsar.model.RAJ.value == new_raj
    
    def test_get_free_parameters_units(self):
        """Test that get_free_parameters returns quantities with units."""
        pulsar = MockPulsar(complexity='simple', n_toas=3)
        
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
        
        assert_has_units(params['RAJ'], "RAJ free parameter")
        assert_is_angle_quantity(params['RAJ'], "RAJ free parameter")
        
        assert_has_units(params['DECJ'], "DECJ free parameter")
        assert_is_angle_quantity(params['DECJ'], "DECJ free parameter")
    
    def test_set_free_parameters_units(self):
        """Test that set_free_parameters accepts quantities with units."""
        pulsar = MockPulsar(complexity='simple', n_toas=3)
        
        # Test setting free parameters with units
        new_params = {
            'F0': 200.0 * u.Hz,
            'F1': -2e-15 * u.Hz / u.s,
            'RAJ': 13.0 * u.hourangle,
            'DECJ': 31.0 * u.deg
        }
        
        pulsar.set_free_parameters(new_params)
        
        # Verify all parameters were set with units
        assert_has_units(pulsar.model.F0.value, "F0 after setting")
        assert_is_frequency_quantity(pulsar.model.F0.value, "F0 after setting")
        
        assert_has_units(pulsar.model.F1.value, "F1 after setting")
        
        assert_has_units(pulsar.model.RAJ.value, "RAJ after setting")
        assert_is_angle_quantity(pulsar.model.RAJ.value, "RAJ after setting")
        
        assert_has_units(pulsar.model.DECJ.value, "DECJ after setting")
        assert_is_angle_quantity(pulsar.model.DECJ.value, "DECJ after setting")
    
    def test_get_residuals_data_units(self):
        """Test that get_residuals_data returns quantities with units."""
        pulsar = MockPulsar(complexity='simple', n_toas=5)
        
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
        """Test that fit method preserves units."""
        pulsar = MockPulsar(complexity='simple', n_toas=3)
        
        # Test fitting
        result = pulsar.fit()
        
        # Verify units are preserved after fitting
        mjds = pulsar.toas.get_mjds()
        errors = pulsar.toas.get_errors()
        freqs = pulsar.toas.freqs
        residuals = pulsar.residuals.time_resids
        
        assert_array_has_units(mjds, "TOA MJDs after fit")
        assert_array_is_time_quantity(mjds, "TOA MJDs after fit")
        
        assert_array_has_units(errors, "TOA errors after fit")
        assert_array_is_time_quantity(errors, "TOA errors after fit")
        
        assert_array_has_units(freqs, "TOA frequencies after fit")
        assert_array_is_frequency_quantity(freqs, "TOA frequencies after fit")
        
        assert_array_has_units(residuals, "residuals after fit")
        assert_array_is_time_quantity(residuals, "residuals after fit")
    
    def test_mock_parameter_units(self):
        """Test that MockParameter handles units correctly."""
        # Test frequency parameter
        f0_param = MockParameter(100.0, u.Hz)
        assert_has_units(f0_param.value, "MockParameter F0")
        assert_is_frequency_quantity(f0_param.value, "MockParameter F0")
        
        # Test angle parameter
        raj_param = MockParameter(12.0, u.hourangle)
        assert_has_units(raj_param.value, "MockParameter RAJ")
        assert_is_angle_quantity(raj_param.value, "MockParameter RAJ")
        
        # Test setting value with units
        f0_param.value = 200.0 * u.Hz
        assert_has_units(f0_param.value, "MockParameter F0 after setting")
        assert_is_frequency_quantity(f0_param.value, "MockParameter F0 after setting")
    
    def test_mock_timing_model_units(self):
        """Test that MockTimingModel handles units correctly."""
        model = MockTimingModel(complexity='simple')
        
        # Test frequency parameters
        assert_has_units(model.F0.value, "MockTimingModel F0")
        assert_is_frequency_quantity(model.F0.value, "MockTimingModel F0")
        
        assert_has_units(model.F1.value, "MockTimingModel F1")
        
        # Test angle parameters
        assert_has_units(model.RAJ.value, "MockTimingModel RAJ")
        assert_is_angle_quantity(model.RAJ.value, "MockTimingModel RAJ")
        
        assert_has_units(model.DECJ.value, "MockTimingModel DECJ")
        assert_is_angle_quantity(model.DECJ.value, "MockTimingModel DECJ")
        
        # Test parameter access
        f0_value = model['F0']
        assert_has_units(f0_value, "MockTimingModel F0 access")
        assert_is_frequency_quantity(f0_value, "MockTimingModel F0 access")
    
    def test_mock_toas_units(self):
        """Test that MockTOAs handles units correctly."""
        toas = MockTOAs(n_toas=3, complexity='simple')
        
        # Test MJDs
        mjds = toas.get_mjds()
        assert_array_has_units(mjds, "MockTOAs MJDs")
        assert_array_is_time_quantity(mjds, "MockTOAs MJDs")
        
        # Test errors
        errors = toas.get_errors()
        assert_array_has_units(errors, "MockTOAs errors")
        assert_array_is_time_quantity(errors, "MockTOAs errors")
        
        # Test frequencies
        freqs = toas.freqs
        assert_array_has_units(freqs, "MockTOAs frequencies")
        assert_array_is_frequency_quantity(freqs, "MockTOAs frequencies")
        
        # Test length
        assert len(toas) == 3
        assert toas.n_toas == 3
    
    def test_mock_residuals_units(self):
        """Test that MockResiduals handles units correctly."""
        toas = MockTOAs(n_toas=3, complexity='simple')
        model = MockTimingModel(complexity='simple')
        residuals = MockResiduals(toas, model)
        
        # Test time residuals
        time_resids = residuals.time_resids
        assert_array_has_units(time_resids, "MockResiduals time residuals")
        assert_array_is_time_quantity(time_resids, "MockResiduals time residuals")
        
        # Test phase residuals
        phase_resids = residuals.phase_resids
        assert_array_has_units(phase_resids, "MockResiduals phase residuals")
        assert_is_dimensionless_quantity(phase_resids, "MockResiduals phase residuals")
        
        # Test statistical measures
        assert_is_dimensionless_quantity(residuals.chi2, "MockResiduals chi2")
        assert_is_dimensionless_quantity(residuals.dof, "MockResiduals dof")
        assert_is_dimensionless_quantity(residuals.reduced_chi2, "MockResiduals reduced_chi2")
    
    def test_mock_fitter_units(self):
        """Test that MockFitter handles units correctly."""
        toas = MockTOAs(n_toas=3, complexity='simple')
        model = MockTimingModel(complexity='simple')
        fitter = MockFitter(toas, model)
        
        # Test residuals
        residuals = fitter.resids
        time_resids = residuals.time_resids
        assert_array_has_units(time_resids, "MockFitter residuals")
        assert_array_is_time_quantity(time_resids, "MockFitter residuals")
        
        # Test fitting
        result = fitter.fit_toas()
        assert result is None  # MockFitter doesn't return anything
        
        # Verify residuals still have units after fitting
        time_resids_after = fitter.resids.time_resids
        assert_array_has_units(time_resids_after, "MockFitter residuals after fit")
        assert_array_is_time_quantity(time_resids_after, "MockFitter residuals after fit")
    
    def test_complexity_variations_units(self):
        """Test that different complexity levels maintain units."""
        for complexity in ['simple', 'medium', 'complex']:
            pulsar = MockPulsar(complexity=complexity, n_toas=3)
            
            # Verify all quantities have units regardless of complexity
            mjds = pulsar.toas.get_mjds()
            errors = pulsar.toas.get_errors()
            freqs = pulsar.toas.freqs
            residuals = pulsar.residuals.time_resids
            
            assert_array_has_units(mjds, f"TOA MJDs ({complexity})")
            assert_array_is_time_quantity(mjds, f"TOA MJDs ({complexity})")
            
            assert_array_has_units(errors, f"TOA errors ({complexity})")
            assert_array_is_time_quantity(errors, f"TOA errors ({complexity})")
            
            assert_array_has_units(freqs, f"TOA frequencies ({complexity})")
            assert_array_is_frequency_quantity(freqs, f"TOA frequencies ({complexity})")
            
            assert_array_has_units(residuals, f"residuals ({complexity})")
            assert_array_is_time_quantity(residuals, f"residuals ({complexity})")
    
    def test_toa_deletion_units(self):
        """Test that TOA deletion preserves units."""
        pulsar = MockPulsar(complexity='simple', n_toas=5)
        
        # Get original data with units
        original_mjds = pulsar.toas.get_mjds()
        original_errors = pulsar.toas.get_errors()
        original_freqs = pulsar.toas.freqs
        original_residuals = pulsar.residuals.time_resids
        
        # Verify original data has units
        assert_array_has_units(original_mjds, "original TOA MJDs")
        assert_array_is_time_quantity(original_mjds, "original TOA MJDs")
        
        # Delete a TOA
        pulsar.delete_toa(0)
        
        # Verify remaining data still has units
        remaining_mjds = pulsar.toas.get_mjds()
        remaining_errors = pulsar.toas.get_errors()
        remaining_freqs = pulsar.toas.freqs
        remaining_residuals = pulsar.residuals.time_resids
        
        assert_array_has_units(remaining_mjds, "remaining TOA MJDs")
        assert_array_is_time_quantity(remaining_mjds, "remaining TOA MJDs")
        
        assert_array_has_units(remaining_errors, "remaining TOA errors")
        assert_array_is_time_quantity(remaining_errors, "remaining TOA errors")
        
        assert_array_has_units(remaining_freqs, "remaining TOA frequencies")
        assert_array_is_frequency_quantity(remaining_freqs, "remaining TOA frequencies")
        
        assert_array_has_units(remaining_residuals, "remaining residuals")
        assert_array_is_time_quantity(remaining_residuals, "remaining residuals")
        
        # Verify length decreased
        assert len(remaining_mjds) == len(original_mjds) - 1
