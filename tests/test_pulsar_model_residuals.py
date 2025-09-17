"""Tests for PulsarModel residual data methods.

This module tests the residual data source selection logic and ensures that
get_current_residuals() provides consistent data based on model state.
"""

from unittest.mock import patch

import numpy as np
import pytest
from astropy import units as u

from pylk.core.models.pulsar import PulsarModel


class TestPulsarModelResiduals:
    """Test suite for PulsarModel residual methods."""

    def test_get_current_residuals_prefit(self):
        """Test get_current_residuals returns prefit when not fitted."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Ensure model is not fitted
        model._is_fitted = False
        
        # Mock the residual methods
        with patch.object(model, 'get_prefit_residuals') as mock_prefit:
            with patch.object(model, 'get_postfit_residuals') as mock_postfit:
                mock_prefit.return_value = {
                    'mjd': np.array([50000.0, 50001.0]) * u.d,
                    'res': np.array([0.1, 0.2]) * u.us,
                    'err': np.array([0.01, 0.02]) * u.us,
                    'type': 'prefit',
                    'n': 2,
                    'rms_us': 0.0
                }
                
                # Test get_current_residuals
                residuals = model.get_current_residuals()
                
                # Verify prefit method was called
                mock_prefit.assert_called_once()
                mock_postfit.assert_not_called()
                
                # Verify correct data returned
                assert residuals['type'] == 'prefit'
                assert residuals['n'] == 2

    def test_get_current_residuals_postfit(self):
        """Test get_current_residuals returns postfit when fitted."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Ensure model is fitted
        model._is_fitted = True
        
        # Mock the residual methods
        with patch.object(model, 'get_prefit_residuals') as mock_prefit:
            with patch.object(model, 'get_postfit_residuals') as mock_postfit:
                mock_postfit.return_value = {
                    'mjd': np.array([50000.0, 50001.0]) * u.d,
                    'res': np.array([0.05, 0.15]) * u.us,
                    'err': np.array([0.01, 0.02]) * u.us,
                    'type': 'postfit',
                    'n': 2,
                    'rms_us': 0.0
                }
                
                # Test get_current_residuals
                residuals = model.get_current_residuals()
                
                # Verify postfit method was called
                mock_postfit.assert_called_once()
                mock_prefit.assert_not_called()
                
                # Verify correct data returned
                assert residuals['type'] == 'postfit'
                assert residuals['n'] == 2

    def test_get_current_residuals_consistency(self):
        """Test get_current_residuals provides consistent data structure."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test both fitted and unfitted states
        for is_fitted in [False, True]:
            model._is_fitted = is_fitted
            
            with patch.object(model, 'get_prefit_residuals') as mock_prefit:
                with patch.object(model, 'get_postfit_residuals') as mock_postfit:
                    # Mock consistent data structure
                    mock_data = {
                        'mjd': np.array([50000.0, 50001.0]) * u.d,
                        'res': np.array([0.1, 0.2]) * u.us,
                        'err': np.array([0.01, 0.02]) * u.us,
                        'type': 'prefit' if not is_fitted else 'postfit',
                        'n': 2,
                        'rms_us': 0.0
                    }
                    
                    if is_fitted:
                        mock_postfit.return_value = mock_data
                    else:
                        mock_prefit.return_value = mock_data
                    
                    # Test get_current_residuals
                    residuals = model.get_current_residuals()
                    
                    # Verify consistent data structure
                    assert 'mjd' in residuals
                    assert 'res' in residuals
                    assert 'err' in residuals
                    assert 'type' in residuals
                    assert 'n' in residuals
                    assert 'rms_us' in residuals
                    
                    # Verify data types
                    assert hasattr(residuals['mjd'], 'unit')
                    assert hasattr(residuals['res'], 'unit')
                    assert hasattr(residuals['err'], 'unit')
                    assert isinstance(residuals['type'], str)
                    assert isinstance(residuals['n'], int)
                    assert isinstance(residuals['rms_us'], (int, float))

    def test_units_preservation_in_get_current_residuals(self):
        """Test that get_current_residuals preserves units."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test prefit residuals with units
        residuals = model.get_current_residuals()
        
        # Verify units are preserved
        assert hasattr(residuals['mjd'], 'unit')
        assert hasattr(residuals['res'], 'unit')
        assert hasattr(residuals['err'], 'unit')
        
        # Verify correct units
        assert residuals['mjd'].unit == u.d
        assert residuals['res'].unit == u.us
        assert residuals['err'].unit == u.us

    def test_units_preservation_after_fitting(self):
        """Test units preservation after fitting."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Perform fit
        model.fit_model(["F0"], {})
        
        # Test postfit residuals with units
        residuals = model.get_current_residuals()
        
        # Verify units are still preserved
        assert hasattr(residuals['mjd'], 'unit')
        assert hasattr(residuals['res'], 'unit')
        assert hasattr(residuals['err'], 'unit')
        
        # Verify correct units
        assert residuals['mjd'].unit == u.d
        assert residuals['res'].unit == u.us
        assert residuals['err'].unit == u.us

    def test_get_current_residuals_no_postfit_method(self):
        """Test get_current_residuals falls back to prefit when no postfit method."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Ensure model is fitted but has no postfit method
        model._is_fitted = True
        
        # Mock hasattr to return False for get_postfit_residuals
        with patch('builtins.hasattr', side_effect=lambda obj, attr: attr != 'get_postfit_residuals'):
            with patch.object(model, 'get_prefit_residuals') as mock_prefit:
                mock_prefit.return_value = {
                    'mjd': np.array([50000.0, 50001.0]) * u.d,
                    'res': np.array([0.1, 0.2]) * u.us,
                    'err': np.array([0.01, 0.02]) * u.us,
                    'type': 'prefit',
                    'n': 2,
                    'rms_us': 0.0
                }
                
                # Test get_current_residuals
                residuals = model.get_current_residuals()
                
                # Verify prefit method was called as fallback
                mock_prefit.assert_called_once()
                
                # Verify correct data returned
                assert residuals['type'] == 'prefit'

    def test_get_current_residuals_state_transition(self):
        """Test get_current_residuals behavior during state transitions."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test unfitted state
        model._is_fitted = False
        with patch.object(model, 'get_prefit_residuals') as mock_prefit:
            with patch.object(model, 'get_postfit_residuals') as mock_postfit:
                mock_prefit.return_value = {'type': 'prefit'}
                
                residuals = model.get_current_residuals()
                assert residuals['type'] == 'prefit'
                mock_prefit.assert_called_once()
                mock_postfit.assert_not_called()
        
        # Test fitted state
        model._is_fitted = True
        with patch.object(model, 'get_prefit_residuals') as mock_prefit:
            with patch.object(model, 'get_postfit_residuals') as mock_postfit:
                mock_postfit.return_value = {'type': 'postfit'}
                
                residuals = model.get_current_residuals()
                assert residuals['type'] == 'postfit'
                mock_postfit.assert_called_once()
                mock_prefit.assert_not_called()

    def test_get_current_residuals_error_handling(self):
        """Test get_current_residuals error handling."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test when prefit method raises exception
        with patch.object(model, 'get_prefit_residuals', side_effect=RuntimeError("Test error")):
            with pytest.raises(RuntimeError, match="Test error"):
                model.get_current_residuals()

    def test_get_current_residuals_fitted_with_exception(self):
        """Test get_current_residuals when fitted but postfit raises exception."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Ensure model is fitted
        model._is_fitted = True
        
        # Mock postfit method to raise exception
        with patch.object(model, 'get_postfit_residuals', side_effect=RuntimeError("Postfit error")):
            with patch.object(model, 'get_prefit_residuals') as mock_prefit:
                mock_prefit.return_value = {'type': 'prefit'}
                
                # Should fall back to prefit
                residuals = model.get_current_residuals()
                assert residuals['type'] == 'prefit'
                mock_prefit.assert_called_once()

    def test_get_current_residuals_data_consistency_across_calls(self):
        """Test that get_current_residuals returns consistent data across multiple calls."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test multiple calls in same state
        residuals1 = model.get_current_residuals()
        residuals2 = model.get_current_residuals()
        
        # Verify data structure consistency
        assert residuals1.keys() == residuals2.keys()
        assert residuals1['type'] == residuals2['type']
        assert residuals1['n'] == residuals2['n']
        
        # Verify units consistency
        assert residuals1['mjd'].unit == residuals2['mjd'].unit
        assert residuals1['res'].unit == residuals2['res'].unit
        assert residuals1['err'].unit == residuals2['err'].unit

    def test_get_current_residuals_vs_direct_calls(self):
        """Test that get_current_residuals matches direct method calls."""
        model = PulsarModel(backend="mock")
        model.load_mock_data()
        
        # Test unfitted state
        model._is_fitted = False
        current_residuals = model.get_current_residuals()
        prefit_residuals = model.get_prefit_residuals()
        
        # Should be identical
        assert current_residuals['type'] == prefit_residuals['type']
        assert current_residuals['n'] == prefit_residuals['n']
        
        # Test fitted state
        model._is_fitted = True
        if hasattr(model, 'get_postfit_residuals'):
            current_residuals = model.get_current_residuals()
            postfit_residuals = model.get_postfit_residuals()
            
            # Should be identical
            assert current_residuals['type'] == postfit_residuals['type']
            assert current_residuals['n'] == postfit_residuals['n']
