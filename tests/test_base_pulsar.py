"""
Unit tests for BasePulsar abstract class.

Tests the abstract interface and ensures proper inheritance patterns.
"""

from io import StringIO
from pathlib import Path
from typing import Any, Dict, List, Union
from unittest.mock import Mock

import pytest

from pylk.core.models.base_pulsar import BasePulsar


class ConcretePulsar(BasePulsar):
    """Concrete implementation of BasePulsar for testing."""

    def __init__(self, par_file, tim_file, **kwargs):
        # Set backend information for status display
        kwargs["backend_name"] = "Test"
        kwargs["backend_type"] = "Test Backend"

        self._model = Mock()
        self._toas = Mock()
        self._fitter = Mock()
        self._residuals = Mock()

        # Setup mock attributes
        self._model.free_params = ["F0", "F1"]
        self._model.params = ["F0", "F1", "F2"]  # Add params attribute for fit method
        self._residuals.chi2 = 100.0
        self._residuals.reduced_chi2 = 1.5
        self._residuals.dof = 50
        self._residuals.time_resids = [1.0, 2.0, 3.0]
        self._residuals.phase_resids = [0.1, 0.2, 0.3]

        self._toas.get_mjds.return_value = [56000.0, 56001.0, 56002.0]
        self._toas.get_errors.return_value = [0.1, 0.2, 0.3]

        # Call parent constructor which handles status manager and load_data
        super().__init__(par_file, tim_file, **kwargs)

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

    def load_data(
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO],
        **kwargs,
    ) -> None:
        """Load data using new interface - just a pass for testing"""
        pass

    def create_fitter(self, fitter_type: str = "auto", **kwargs):
        return self._fitter

    def get_parameter_value(self, param_name: str) -> Any:
        """Get parameter value for testing"""
        if hasattr(self._model, param_name):
            return getattr(self._model, param_name)  # Return full parameter object
        raise AttributeError(f"Parameter '{param_name}' not found")

    def set_parameter_value(self, param_name: str, value: Any) -> None:
        """Set parameter value for testing"""
        if hasattr(self._model, param_name):
            getattr(self._model, param_name).value = value
        else:
            raise AttributeError(f"Parameter '{param_name}' not found")

    def get_free_parameters(self) -> Dict[str, Any]:
        """Get free parameters for testing"""
        return {param: getattr(self._model, param) for param in self._model.free_params}

    def set_free_parameters(self, params: Dict[str, Any]) -> None:
        """Set free parameters for testing"""
        for param_name, value in params.items():
            if hasattr(self._model, param_name):
                getattr(self._model, param_name).value = value
            else:
                raise AttributeError(f"Parameter '{param_name}' not found")

    def get_residuals_data(self) -> Dict[str, Any]:
        """Get residuals data for testing"""
        if self._residuals is None:
            return {}

        return {
            "mjd": self._toas.get_mjds(),
            "res": self._residuals.time_resids,
            "err": self._toas.get_errors(),
            "n": len(self._toas.get_mjds()),
            "rms_us": 1.0,  # Mock RMS value
            "chi2": self._residuals.chi2,
            "reduced_chi2": self._residuals.reduced_chi2,
            "dof": self._residuals.dof,
        }

    def update_parameter_states(self, selected_parameters: List[str]) -> None:
        """Update parameter states for testing"""
        self._model.free_params = selected_parameters

    def compute_residuals(self) -> Dict[str, Any]:
        """Compute residuals for testing"""
        return {
            "mjd": self._toas.get_mjds(),
            "res": self._residuals.time_resids,
            "err": self._toas.get_errors(),
        }


class TestBasePulsar:
    """Test BasePulsar abstract class interface."""

    def test_cannot_instantiate_abstract_class(self):
        """Test that BasePulsar cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BasePulsar()

    def test_concrete_implementation_works(self):
        """Test that concrete implementation works correctly."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        assert pulsar.model is not None
        assert pulsar.toas is not None
        assert pulsar.fitter is not None
        assert pulsar.residuals is not None

    def test_fit_method(self):
        """Test the fit convenience method."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        result = pulsar.fit(params=["F0"])

        # Check the new format returned by fit method
        assert "success" in result
        assert "statistics" in result
        assert "parameters" in result
        assert result["success"] is True

        # Check statistics
        stats = result["statistics"]
        assert "chi2" in stats
        assert "reduced_chi2" in stats
        assert "dof" in stats
        assert "rms" in stats

        # Check that values are retrieved correctly (mocked values)
        assert stats["chi2"] is not None
        assert stats["reduced_chi2"] is not None
        assert stats["dof"] is not None

    def test_get_parameter_value(self):
        """Test parameter value retrieval."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        pulsar._model.F0 = Mock()
        pulsar._model.F0.value = 100.0

        value = pulsar.get_parameter_value("F0")
        assert value == pulsar._model.F0  # Should return the full parameter object

    def test_get_parameter_value_missing(self):
        """Test parameter value retrieval for missing parameter."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        # Remove the F0 attribute to simulate missing parameter
        delattr(pulsar._model, "F0")

        with pytest.raises(AttributeError):
            pulsar.get_parameter_value("F0")

    def test_set_parameter_value(self):
        """Test parameter value setting."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        pulsar._model.F0 = Mock()
        pulsar._model.F0.value = 100.0

        pulsar.set_parameter_value("F0", 200.0)
        assert pulsar._model.F0.value == 200.0

    def test_set_parameter_value_missing(self):
        """Test parameter value setting for missing parameter."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        # Remove the F0 attribute to simulate missing parameter
        delattr(pulsar._model, "F0")

        with pytest.raises(AttributeError):
            pulsar.set_parameter_value("F0", 100.0)

    def test_get_free_parameters(self):
        """Test free parameters retrieval."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        # Setup mock parameter values
        pulsar._model.F0 = Mock()
        pulsar._model.F0.value = 100.0
        pulsar._model.F1 = Mock()
        pulsar._model.F1.value = 200.0

        params = pulsar.get_free_parameters()
        assert "F0" in params
        assert "F1" in params
        assert params["F0"] == pulsar._model.F0  # Should return parameter objects
        assert params["F1"] == pulsar._model.F1

    def test_set_free_parameters(self):
        """Test free parameters setting."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        # Setup mock parameter objects
        pulsar._model.F0 = Mock()
        pulsar._model.F1 = Mock()

        pulsar.set_free_parameters({"F0": 150.0, "F1": 250.0})
        assert pulsar._model.F0.value == 150.0
        assert pulsar._model.F1.value == 250.0

    def test_get_residuals_data(self):
        """Test residuals data retrieval."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        data = pulsar.get_residuals_data()

        # Check for new format expected by PulsarModel
        assert "mjd" in data
        assert "res" in data
        assert "err" in data
        assert "n" in data
        assert "rms_us" in data
        assert "chi2" in data
        assert "reduced_chi2" in data
        assert "dof" in data

        assert data["chi2"] == 100.0
        assert data["reduced_chi2"] == 1.5
        assert data["dof"] == 50
        assert data["n"] == 3  # 3 TOAs in mock data

    def test_get_residuals_data_no_residuals(self):
        """Test residuals data retrieval when residuals is None."""
        pulsar = ConcretePulsar("test.par", "test.tim")
        pulsar._residuals = None

        data = pulsar.get_residuals_data()
        assert data == {}

    def test_load_data_string_interface(self):
        """Test load_data interface with string content."""
        ConcretePulsar(StringIO("PAR content"), StringIO("TIM content"))
        # Should not raise exception

    def test_load_data_file_interface(self):
        """Test load_data interface with file paths."""
        ConcretePulsar("test.par", "test.tim")
        # Should not raise exception

    def test_load_data_file_like_interface(self):
        """Test load_data interface with file-like objects."""
        ConcretePulsar(StringIO("PAR"), StringIO("TIM"))
        # Should not raise exception

    def test_create_fitter_interface(self):
        """Test create_fitter interface."""
        pulsar = ConcretePulsar("test.par", "test.tim")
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
            def __init__(self, par_file, tim_file, **kwargs):
                kwargs["backend_name"] = "Test"
                kwargs["backend_type"] = "Test Backend"
                self._model = Mock()
                self._toas = Mock()
                self._fitter = Mock()
                self._residuals = Mock()
                super().__init__(par_file, tim_file, **kwargs)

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

            def load_data(
                self,
                par_file: Union[str, Path, StringIO],
                tim_file: Union[str, Path, StringIO],
                **kwargs,
            ) -> None:
                pass

            def create_fitter(self, fitter_type: str = "auto", **kwargs):
                return self._fitter

            def get_parameter_value(self, param_name: str) -> Any:
                return 0.0

            def set_parameter_value(self, param_name: str, value: Any) -> None:
                pass

            def get_free_parameters(self) -> Dict[str, Any]:
                return {}

            def set_free_parameters(self, params: Dict[str, Any]) -> None:
                pass

            def get_residuals_data(self) -> Dict[str, Any]:
                return {}

            def update_parameter_states(self, selected_parameters: List[str]) -> None:
                pass

            def compute_residuals(self) -> Dict[str, Any]:
                return {}

        # Should not raise exception
        pulsar = CompletePulsar("test.par", "test.tim")
        assert pulsar is not None
