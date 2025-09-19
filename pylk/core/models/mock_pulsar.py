"""
Mock pulsar implementation providing PINT-compatible mock objects.

This module provides the MockPulsar class that creates mock objects
mimicking PINT's interface for fast testing without PINT dependency.
"""

from io import StringIO
from pathlib import Path
from typing import Any, Dict, List, Union

import astropy.units as u
import numpy as np

from .base_pulsar import BasePulsar
from .fitter_base import BaseFitter


class MockFitter(BaseFitter):
    """Standardized mock fitter for testing"""

    def __init__(self, toas, model):
        super().__init__(model, toas)
        self._toas = toas
        self._model = model

    def fit(self) -> Dict[str, Any]:
        """Run mock fitting with standardized return format"""
        try:
            # Simulate fitting by updating parameters slightly
            for param_name in self._model.free_params:
                if hasattr(self._model, param_name):
                    param = getattr(self._model, param_name)
                    if hasattr(param, "value"):
                        # Simulate parameter update
                        current_value = param.value
                        if hasattr(current_value, "value"):
                            # It's a Quantity
                            new_value = current_value.value * (1 + np.random.normal(0, 0.01))
                            param.value = new_value * current_value.unit
                        else:
                            # It's a plain number
                            param.value = current_value * (1 + np.random.normal(0, 0.01))

            # Create mock residuals
            self._resids = MockResiduals(self._toas, self._model)

            # Return standardized result format
            self.result = {
                "success": True,
                "message": "Mock fit completed successfully",
                "fun": self._resids.chi2,
                "nfev": 10,  # Mock value
                "nit": 5,  # Mock value
                "parameters": self._get_parameter_values(),
                "statistics": self._get_fit_statistics(),
            }

            return self.result

        except Exception as e:
            self.result = {
                "success": False,
                "message": f"Mock fit failed: {e}",
                "fun": None,
                "nfev": None,
                "nit": None,
                "parameters": {},
                "statistics": {},
            }
            return self.result

    def _get_parameter_values(self) -> Dict[str, Any]:
        """Get current parameter values"""
        try:
            param_values = {}
            for param_name in self._model.params:
                param = getattr(self._model, param_name)
                if hasattr(param, "value"):
                    param_values[param_name] = param.value
                else:
                    param_values[param_name] = param
            return param_values
        except Exception:
            return {}

    def _get_fit_statistics(self) -> Dict[str, Any]:
        """Get fit statistics"""
        try:
            if hasattr(self, "_resids") and self._resids is not None:
                return {
                    "chi2": self._resids.chi2,
                    "dof": self._resids.dof,
                    "reduced_chi2": self._resids.reduced_chi2,
                }
            return {"chi2": None, "dof": None, "reduced_chi2": None}
        except Exception:
            return {"chi2": None, "dof": None, "reduced_chi2": None}


class MockTimingModel:
    """Mock timing model that mimics PINT TimingModel interface"""

    def __init__(self, complexity: str = "simple"):
        self.complexity = complexity
        self._params = self._create_parameters()
        self._free_params = ["F0", "F1", "RAJ", "DECJ"]

    def _create_parameters(self) -> Dict[str, Any]:
        """Create mock parameters based on complexity"""
        params = {}

        # Basic parameters
        params["F0"] = MockParameter(100.0, u.Hz, "Frequency")
        params["F1"] = MockParameter(-1e-15, u.Hz / u.s, "Frequency derivative")
        params["RAJ"] = MockParameter(0.0, u.rad, "Right ascension")
        params["DECJ"] = MockParameter(0.0, u.rad, "Declination")

        if self.complexity in ["medium", "complex"]:
            params["F2"] = MockParameter(-1e-25, u.Hz / u.s**2, "Second frequency derivative")
            params["DM"] = MockParameter(10.0, u.pc / u.cm**3, "Dispersion measure")

        if self.complexity == "complex":
            params["PB"] = MockParameter(1.0, u.d, "Orbital period")
            params["A1"] = MockParameter(
                1.0, u.s, "Projected semi-major axis"
            )  # ls = light seconds
            params["ECC"] = MockParameter(0.1, u.dimensionless_unscaled, "Eccentricity")
            params["T0"] = MockParameter(50000.0, u.d, "Epoch of periastron")

        return params

    def __getattr__(self, name: str) -> Any:
        """Get parameter by name"""
        if name in self._params:
            return self._params[name]
        raise AttributeError(f"Parameter '{name}' not found")

    def __getitem__(self, name: str) -> Any:
        """Get parameter by name using subscripting"""
        if name in self._params:
            return self._params[name]  # Return the parameter object, not just the value
        raise KeyError(f"Parameter '{name}' not found")

    @property
    def free_params(self) -> List[str]:
        """Get free parameters"""
        return self._free_params

    @free_params.setter
    def free_params(self, params: List[str]) -> None:
        """Set free parameters"""
        self._free_params = params

    @property
    def fittable_params(self) -> List[str]:
        """Get fittable parameters (same as free_params for mock)"""
        return self._free_params

    @property
    def params(self) -> Dict[str, Any]:
        """Get all parameters as a dictionary"""
        return self._params

    @property
    def components(self) -> Dict[str, Any]:
        """Get components dictionary for GUI compatibility"""
        # Create a simple components structure for GUI compatibility
        # Group parameters by logical components
        components = {}

        # Basic timing parameters
        basic_params = ["F0", "F1", "F2"]
        components["Timing"] = type(
            "Component", (), {"params": [p for p in basic_params if p in self._params]}
        )()

        # Astrometric parameters
        astro_params = ["RAJ", "DECJ"]
        components["Astrometry"] = type(
            "Component", (), {"params": [p for p in astro_params if p in self._params]}
        )()

        # Dispersion parameters
        dm_params = ["DM"]
        components["Dispersion"] = type(
            "Component", (), {"params": [p for p in dm_params if p in self._params]}
        )()

        # Binary parameters
        binary_params = ["PB", "A1", "ECC", "T0"]
        components["Binary"] = type(
            "Component", (), {"params": [p for p in binary_params if p in self._params]}
        )()

        return components


class MockParameter:
    """Mock parameter that mimics PINT parameter interface"""

    def __init__(self, value: float, units: u.Unit, description: str = ""):
        self._value = value * units  # Store as Quantity
        self.units = units
        self.description = description
        self.frozen = False
        self.quantity = value * units

    @property
    def value(self):
        """Return the parameter value as a Quantity with units."""
        return self._value

    @value.setter
    def value(self, new_value):
        """Set the parameter value, preserving units if it's a Quantity."""
        if hasattr(new_value, "unit"):
            # If it's already a Quantity, use it directly
            self._value = new_value
        else:
            # If it's a plain number, assume it's in the same units
            self._value = new_value * self.units

    def __str__(self) -> str:
        return f"{self._value.value} {self._value.unit}"


class MockTOAs:
    """Mock TOAs that mimics PINT TOAs interface"""

    def __init__(self, n_toas: int = 50, complexity: str = "simple"):
        self.n_toas = n_toas
        self.complexity = complexity
        self._create_mock_data()

    def _create_mock_data(self) -> None:
        """Create mock TOA data"""
        # Time range
        mjd_start = 56000.0
        mjd_end = 59000.0

        # Generate random MJDs with units
        self._mjds = np.random.uniform(mjd_start, mjd_end, self.n_toas) * u.d
        self._mjds = np.sort(self._mjds)

        # Generate frequencies
        if self.complexity == "simple":
            self._freqs = np.full(self.n_toas, 1400.0) * u.MHz
        elif self.complexity == "medium":
            self._freqs = np.random.uniform(400, 2000, self.n_toas) * u.MHz
        else:  # complex
            self._freqs = np.random.uniform(300, 3000, self.n_toas) * u.MHz

        # Generate errors
        self._errors = np.random.uniform(0.1, 2.0, self.n_toas) * u.us

        # Generate observatory codes
        observatories = ["@", "GBT", "AO", "VLA"]
        self._obs = np.random.choice(observatories, self.n_toas)

        # Create table-like structure
        self.table = {
            "index": np.arange(self.n_toas),
            "mjd": self._mjds,
            "freq": self._freqs,
            "error": self._errors,
            "obs": self._obs,
        }

        # Ephemeris info
        self.ephem = "DE421"
        self.planets = True
        self.clock_corr_info = {"bipm_version": "BIPM2017"}

    def get_mjds(self) -> u.Quantity:
        """Get MJDs as Astropy Quantity with units"""
        return self._mjds

    def get_errors(self) -> u.Quantity:
        """Get TOA errors as Astropy Quantity with units"""
        return self._errors

    @property
    def freqs(self) -> np.ndarray:
        """Get frequencies"""
        return self._freqs

    @property
    def ntoas(self) -> int:
        """Get number of TOAs"""
        return self.n_toas

    def __len__(self) -> int:
        """Get number of TOAs (for len() calls)"""
        return self.n_toas

    def filter_toas(self, mask: np.ndarray) -> "MockTOAs":
        """Create new MockTOAs with filtered data (for TOA deletion)"""
        if not isinstance(mask, np.ndarray):
            raise TypeError(f"Mask must be numpy array, got {type(mask)}")

        if len(mask) != self.n_toas:
            raise ValueError(f"Mask length {len(mask)} does not match TOAs length {self.n_toas}")

        if not np.any(mask):
            raise ValueError("Cannot create MockTOAs with no TOAs - mask is all False")

        try:
            # Create new instance with filtered data
            filtered_toas = MockTOAs(n_toas=np.sum(mask), complexity=self.complexity)

            # Copy filtered data
            filtered_toas._mjds = self._mjds[mask]
            filtered_toas._errors = self._errors[mask]
            filtered_toas._freqs = self._freqs[mask]
            filtered_toas._obs = self._obs[mask]

            # Update table
            filtered_toas.table = {
                "index": np.arange(filtered_toas.n_toas),
                "mjd": filtered_toas._mjds,
                "freq": filtered_toas._freqs,
                "error": filtered_toas._errors,
                "obs": filtered_toas._obs,
            }

            return filtered_toas

        except Exception as e:
            raise RuntimeError(f"Failed to filter MockTOAs: {e}") from e

    @property
    def observatories(self) -> set:
        """Get observatory codes"""
        return set(self._obs)

    def is_wideband(self) -> bool:
        """Check if wideband data"""
        return self.complexity == "complex"

    def apply_clock_corrections(self, include_bipm: bool = False) -> None:
        """Mock clock corrections"""
        pass

    def compute_TDBs(self) -> None:
        """Mock TDB computation"""
        pass

    def compute_posvels(self, planets: bool = False) -> None:
        """Mock position/velocity computation"""
        pass


class MockResiduals:
    """Mock residuals that mimics PINT Residuals interface"""

    def __init__(self, toas: MockTOAs, model: MockTimingModel):
        self.toas = toas
        self.model = model
        self._compute_residuals()

    def _compute_residuals(self) -> None:
        """Compute mock residuals"""
        n_toas = self.toas.ntoas

        # Generate realistic residuals
        if self.model.complexity == "simple":
            # Simple residuals with some noise
            self.time_resids = np.random.normal(0, 1.0, n_toas) * u.us
        elif self.model.complexity == "medium":
            # Medium complexity with some structure
            trend = np.linspace(-2, 2, n_toas)
            noise = np.random.normal(0, 0.5, n_toas)
            self.time_resids = (trend + noise) * u.us
        else:  # complex
            # Complex residuals with multiple components
            trend = np.linspace(-3, 3, n_toas)
            periodic = 2 * np.sin(2 * np.pi * np.linspace(0, 2, n_toas))
            noise = np.random.normal(0, 0.3, n_toas)
            self.time_resids = (trend + periodic + noise) * u.us

        # Phase residuals (convert time to phase)
        if hasattr(self.model, "F0"):
            self.phase_resids = self.time_resids * self.model.F0.value

        # Statistical measures - preserve units in calculation
        self.chi2 = float(np.sum((self.time_resids / self.toas.get_errors()) ** 2))
        self.dof = n_toas - len(self.model.free_params)
        self.reduced_chi2 = self.chi2 / self.dof if self.dof > 0 else 0.0

    def set_residuals(self, residuals_values: np.ndarray) -> None:
        """Set residuals (internal method) - assumes values are already in correct units"""
        # Only accept values that are already in the correct format
        # This method should not create units - that's done during data generation
        if isinstance(residuals_values, u.Quantity):
            # If it's already a Quantity, use it directly
            self.time_resids = residuals_values
        else:
            # If it's a plain array, assume it's already in microseconds
            # This is a fallback for internal use only
            self.time_resids = residuals_values * u.us

        # Update phase residuals if model has F0
        if hasattr(self.model, "F0"):
            self.phase_resids = self.time_resids * self.model.F0.value

        # Recalculate statistical measures - preserve units
        self.chi2 = float(np.sum((self.time_resids / self.toas.get_errors()) ** 2))
        self.dof = len(self.time_resids) - len(self.model.free_params)
        self.reduced_chi2 = self.chi2 / self.dof if self.dof > 0 else 0.0

    def calc_chi2(self) -> float:
        """Calculate chi-squared"""
        return self.chi2

    def calc_whitened_resids(self) -> np.ndarray:
        """Calculate whitened residuals"""
        return self.time_resids / self.toas.get_errors()


class MockPulsar(BasePulsar):
    """
    Mock backend implementation following BasePulsar interface.

    This class provides PINT-compatible mock objects that are completely
    independent of PINT functions for maximum efficiency and backend
    agnosticism. It's designed for fast testing and demonstration purposes.

    Key Features:
    - PINT-compatible mock objects (TimingModel, TOAs, Fitter)
    - Configurable complexity levels (simple, medium, complex)
    - Configurable number of TOAs for testing
    - Full units preservation throughout all operations
    - Duck typing support for file inputs (str/Path/StringIO)
    - No external dependencies for maximum portability

    Example:
        >>> from pylk.core.models.mock_pulsar import MockPulsar
        >>> pulsar = MockPulsar("pulsar.par", "pulsar.tim", complexity="medium")
        >>> f0 = pulsar.get_parameter_value("F0")
        >>> pulsar.set_parameter_value("F0", 200.0)
        >>> fitter = pulsar.create_fitter()
        >>> result = fitter.fit()
    """

    def __init__(
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO],
        **kwargs,
    ):
        """Initialize with Mock backend"""
        # Set backend information for status display
        kwargs["backend_name"] = "Mock"
        kwargs["backend_type"] = "Test/Demo Backend"

        # Extract complexity and n_toas from kwargs or use defaults
        self.complexity = kwargs.get("complexity", "simple")
        self.n_toas = kwargs.get("n_toas", 50)

        self._model = None
        self._toas = None
        self._fitter = None

        # Call parent constructor which handles status manager and load_data
        super().__init__(par_file, tim_file, **kwargs)

    @property
    def model(self) -> MockTimingModel:
        """Direct access to mock TimingModel object"""
        return self._model

    @property
    def toas(self) -> MockTOAs:
        """Direct access to mock TOAs object"""
        return self._toas

    @property
    def fitter(self) -> MockFitter:
        """Direct access to mock Fitter object"""
        return self._fitter

    @property
    def residuals(self) -> MockResiduals:
        """Direct access to mock Residuals object"""
        return self._residuals

    @model.setter
    def model(self, value: MockTimingModel) -> None:
        """Set mock TimingModel object"""
        self._model = value

    @toas.setter
    def toas(self, value: MockTOAs) -> None:
        """Set mock TOAs object and update residuals to match"""
        self._toas = value
        # Update residuals to match the new TOAs
        self._residuals = MockResiduals(self._toas, self._model)

    @fitter.setter
    def fitter(self, value: MockFitter) -> None:
        """Set mock Fitter object"""
        self._fitter = value

    @residuals.setter
    def residuals(self, value: MockResiduals) -> None:
        """Set mock Residuals object"""
        self._residuals = value

    def load_data(
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO],
        **kwargs,
    ) -> None:
        """Load mock data for testing/demonstration"""
        # Create mock model and TOAs
        self._model = self._create_mock_model()
        self._toas = self._create_mock_toas()
        self._fitter = MockFitter(self._toas, self._model)
        self._residuals = MockResiduals(self._toas, self._model)

        # Update status bar after successful loading (inherited from BasePulsar)
        self._update_backend_status()

    def _create_mock_model(self):
        """Create mock timing model"""
        return MockTimingModel(complexity=self.complexity)

    def _create_mock_toas(self):
        """Create mock TOAs"""
        return MockTOAs(n_toas=self.n_toas, complexity=self.complexity)

    def create_fitter(self, fitter_type: str = "auto", **kwargs) -> BaseFitter:
        """Create standardized mock fitter"""
        self._fitter = MockFitter(self._toas, self._model)
        return self._fitter

    def delete_toa(self, index: int) -> None:
        """Delete a TOA by index"""
        if index < 0 or index >= self._toas.n_toas:
            raise IndexError(f"TOA index {index} out of range")

        # Create a mask to exclude the TOA at the given index
        mask = np.ones(self._toas.n_toas, dtype=bool)
        mask[index] = False

        # Filter TOAs
        self._toas = self._toas.filter_toas(mask)

        # Update residuals to match the new TOAs
        self._residuals = MockResiduals(self._toas, self._model)

    def get_mock_info(self) -> Dict[str, Any]:
        """Get information about the mock pulsar"""
        return {
            "complexity": self.complexity,
            "n_toas": self.n_toas,
            "parameters": list(self._model.params),
            "free_parameters": list(self._model.free_params),
            "observatories": list(self._toas.observatories),
            "is_wideband": self._toas.is_wideband(),
            "chi2": self._residuals.chi2,
            "reduced_chi2": self._residuals.reduced_chi2,
            "dof": self._residuals.dof,
        }

    def get_parameter_values(self) -> Dict[str, Any]:
        """Get all parameter values with units preserved."""
        params = {}
        for param_name in self._model.params:
            params[param_name] = self.get_parameter_value(param_name)
        return params

    def update_parameter_states(self, selected_parameters: List[str]) -> None:
        """Update parameter states (frozen/unfrozen)."""
        self._model.free_params = selected_parameters

    def compute_residuals(self) -> Dict[str, Any]:
        """Compute residuals with units preserved."""
        # Create residuals if they don't exist
        if not hasattr(self, "_residuals") or self._residuals is None:
            self._residuals = MockResiduals(self._toas, self._model)

        return {
            "mjd": self._toas.get_mjds(),  # Get MJDs from TOAs
            "res": self._residuals.time_resids,  # Use time_resids as residuals
            "err": self._toas.get_errors(),  # Get errors from TOAs
        }
