"""
Unit tests for BasePulsar abstract class.

Tests the abstract interface and ensures proper inheritance patterns.
"""

import pytest
from unittest.mock import Mock, MagicMock
from io import StringIO
from pathlib import Path

from pylk.core.models.base_pulsar import BasePulsar


class ConcretePulsar(BasePulsar):
    """Concrete implementation of BasePulsar for testing."""
    
    def __init__(self):
        self._model = Mock()
        self._toas = Mock()
        self._fitter = Mock()
        self._residuals = Mock()
        
        # Setup mock attributes
        self._model.free_params = ["F0", "F1"]
        self._residuals.chi2 = 100.0
        self._residuals.reduced_chi2 = 1.5
        self._residuals.dof = 50
        self._residuals.time_resids = [1.0, 2.0, 3.0]
        self._residuals.phase_resids = [0.1, 0.2, 0.3]
        
        self._toas.get_mjds.return_value = [56000.0, 56001.0, 56002.0]
        self._toas.get_errors.return_value = [0.1, 0.2, 0.3]
    
    @property
    def model(self):
        return self._model
    
    @property
    def toas(self):
        return self._toas
    
    @property
    def fitter(self):
        return self._fitter
    
    @property
    def residuals(self):
        return self._residuals
    
    def create_fitter(self, fitter_type: str = "auto", **kwargs):
        return self._fitter
    
    def load_from_strings(self, par_content: str, tim_content: str) -> None:
        pass
    
    def load_from_files(self, par_path, tim_path) -> None:
        pass
    
    def load_from_file_like(self, par_file, tim_file) -> None:
        pass


class TestBasePulsar:
    """Test BasePulsar abstract class interface."""
    
    def test_cannot_instantiate_abstract_class(self):
        """Test that BasePulsar cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BasePulsar()
    
    def test_concrete_implementation_works(self):
        """Test that concrete implementation works correctly."""
        pulsar = ConcretePulsar()
        assert pulsar.model is not None
        assert pulsar.toas is not None
        assert pulsar.fitter is not None
        assert pulsar.residuals is not None
    
    def test_fit_method(self):
        """Test the fit convenience method."""
        pulsar = ConcretePulsar()
        result = pulsar.fit(params=["F0"])
        
        assert "chi2" in result
        assert "reduced_chi2" in result
        assert "dof" in result
        assert "fitter" in result
        # Check that values are retrieved correctly (mocked values)
        assert result["chi2"] is not None
        assert result["reduced_chi2"] is not None
        assert result["dof"] is not None
    
    def test_get_parameter_value(self):
        """Test parameter value retrieval."""
        pulsar = ConcretePulsar()
        pulsar._model.F0 = Mock()
        pulsar._model.F0.value = 100.0
        
        value = pulsar.get_parameter_value("F0")
        assert value == 100.0
    
    def test_get_parameter_value_missing(self):
        """Test parameter value retrieval for missing parameter."""
        pulsar = ConcretePulsar()
        # Remove the F0 attribute to simulate missing parameter
        delattr(pulsar._model, 'F0')
        
        with pytest.raises(AttributeError):
            pulsar.get_parameter_value("F0")
    
    def test_set_parameter_value(self):
        """Test parameter value setting."""
        pulsar = ConcretePulsar()
        pulsar._model.F0 = Mock()
        pulsar._model.F0.value = 100.0
        
        pulsar.set_parameter_value("F0", 200.0)
        assert pulsar._model.F0.value == 200.0
    
    def test_set_parameter_value_missing(self):
        """Test parameter value setting for missing parameter."""
        pulsar = ConcretePulsar()
        # Remove the F0 attribute to simulate missing parameter
        delattr(pulsar._model, 'F0')
        
        with pytest.raises(AttributeError):
            pulsar.set_parameter_value("F0", 100.0)
    
    def test_get_free_parameters(self):
        """Test free parameters retrieval."""
        pulsar = ConcretePulsar()
        params = pulsar.get_free_parameters()
        assert params == ["F0", "F1"]
    
    def test_set_free_parameters(self):
        """Test free parameters setting."""
        pulsar = ConcretePulsar()
        pulsar.set_free_parameters(["F0"])
        assert pulsar._model.free_params == ["F0"]
    
    def test_get_residuals_data(self):
        """Test residuals data retrieval."""
        pulsar = ConcretePulsar()
        data = pulsar.get_residuals_data()
        
        assert "time_resids" in data
        assert "phase_resids" in data
        assert "chi2" in data
        assert "reduced_chi2" in data
        assert "dof" in data
        assert "mjds" in data
        assert "errors" in data
        
        assert data["chi2"] == 100.0
        assert data["reduced_chi2"] == 1.5
        assert data["dof"] == 50
    
    def test_get_residuals_data_no_residuals(self):
        """Test residuals data retrieval when residuals is None."""
        pulsar = ConcretePulsar()
        pulsar._residuals = None
        
        data = pulsar.get_residuals_data()
        assert data == {}
    
    def test_load_from_strings_interface(self):
        """Test load_from_strings interface."""
        pulsar = ConcretePulsar()
        # Should not raise exception
        pulsar.load_from_strings("PAR content", "TIM content")
    
    def test_load_from_files_interface(self):
        """Test load_from_files interface."""
        pulsar = ConcretePulsar()
        # Should not raise exception
        pulsar.load_from_files("test.par", "test.tim")
    
    def test_load_from_file_like_interface(self):
        """Test load_from_file_like interface."""
        pulsar = ConcretePulsar()
        # Should not raise exception
        pulsar.load_from_file_like(StringIO("PAR"), StringIO("TIM"))
    
    def test_create_fitter_interface(self):
        """Test create_fitter interface."""
        pulsar = ConcretePulsar()
        fitter = pulsar.create_fitter("auto")
        assert fitter is not None


class TestBasePulsarInheritance:
    """Test BasePulsar inheritance patterns."""
    
    def test_missing_abstract_methods_raises_error(self):
        """Test that missing abstract methods raise TypeError."""
        
        class IncompletePulsar(BasePulsar):
            @property
            def model(self):
                return None
            
            @property
            def toas(self):
                return None
            
            @property
            def fitter(self):
                return None
            
            @property
            def residuals(self):
                return None
        
        with pytest.raises(TypeError):
            IncompletePulsar()
    
    def test_all_abstract_methods_implemented(self):
        """Test that all abstract methods can be implemented."""
        
        class CompletePulsar(BasePulsar):
            def __init__(self):
                self._model = Mock()
                self._toas = Mock()
                self._fitter = Mock()
                self._residuals = Mock()
            
            @property
            def model(self):
                return self._model
            
            @property
            def toas(self):
                return self._toas
            
            @property
            def fitter(self):
                return self._fitter
            
            @property
            def residuals(self):
                return self._residuals
            
            def create_fitter(self, fitter_type: str = "auto", **kwargs):
                return self._fitter
            
            def load_from_strings(self, par_content: str, tim_content: str) -> None:
                pass
            
            def load_from_files(self, par_path, tim_path) -> None:
                pass
            
            def load_from_file_like(self, par_file, tim_file) -> None:
                pass
        
        # Should not raise exception
        pulsar = CompletePulsar()
        assert pulsar is not None
