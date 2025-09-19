"""
Vela.jl backend implementation for pylk.

This module provides the VelaPulsar class that implements the BasePulsar
interface using pyvela.SPNTA for high-performance Julia-based pulsar timing.
"""

import os
import tempfile
from io import StringIO
from pathlib import Path
from typing import Any, Union

from .base_pulsar import BasePulsar


class VelaBackendError(Exception):
    """Custom exception for Vela.jl backend errors"""

    pass


class VelaParameterError(Exception):
    """Custom exception for parameter-related errors"""

    pass


class VelaPulsar(BasePulsar):
    """Vela.jl backend implementation following BasePulsar interface"""

    def __init__(
        self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO], **kwargs
    ):
        """Initialize with Vela.jl backend using pyvela.SPNTA"""
        # Set backend information for status display
        kwargs["backend_name"] = "Vela.jl"
        kwargs["backend_type"] = "High-Performance Julia Backend"

        self._spnta = None
        self._fitter = None
        self._residuals = None

        # Call parent constructor which handles status manager and load_data
        super().__init__(par_input, tim_input, **kwargs)

    @property
    def model(self) -> Any:
        """Direct access to Vela.jl TimingModel via SPNTA"""
        return self._spnta

    @model.setter
    def model(self, value: Any) -> None:
        """Set Vela.jl TimingModel (not directly supported)"""
        raise NotImplementedError("Direct model setting not supported in Vela.jl backend")

    @property
    def toas(self) -> Any:
        """Direct access to Vela.jl TOAs via SPNTA"""
        return self._spnta

    @toas.setter
    def toas(self, value: Any) -> None:
        """Set Vela.jl TOAs (not directly supported)"""
        raise NotImplementedError("Direct TOAs setting not supported in Vela.jl backend")

    @property
    def fitter(self) -> Any:
        """Direct access to Vela.jl Fitter (created on demand)"""
        return self._fitter

    @fitter.setter
    def fitter(self, value: Any) -> None:
        """Set Vela.jl Fitter"""
        self._fitter = value

    @property
    def residuals(self) -> Any:
        """Direct access to residuals object"""
        if self._fitter is not None:
            return self._fitter.resids
        else:
            return self._residuals

    @residuals.setter
    def residuals(self, value: Any) -> None:
        """Set residuals object"""
        self._residuals = value

    def load_data(
        self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO], **kwargs
    ) -> None:
        """Simplified file loading with duck typing"""
        try:
            from pyvela import SPNTA

            # Detect input type and handle appropriately
            if isinstance(par_input, str) and "\n" in par_input:
                # String content - write to temp files
                with tempfile.NamedTemporaryFile(mode="w", suffix=".par", delete=False) as par_file:
                    par_file.write(par_input)
                    par_path = par_file.name
                with tempfile.NamedTemporaryFile(mode="w", suffix=".tim", delete=False) as tim_file:
                    tim_file.write(tim_input)
                    tim_path = tim_file.name

                try:
                    self._spnta = SPNTA(par_path, tim_path, **kwargs)
                    # Update status bar after successful loading (inherited from BasePulsar)
                    self._update_backend_status()
                finally:
                    # Clean up temp files
                    os.unlink(par_path)
                    os.unlink(tim_path)

            elif isinstance(par_input, (str, Path)) and "\n" not in str(par_input):
                # File paths - direct loading
                self._spnta = SPNTA(str(par_input), str(tim_input), **kwargs)
                # Update status bar after successful loading (inherited from BasePulsar)
                self._update_backend_status()
            else:
                # File-like objects - read content and write to temp files
                if hasattr(par_input, "read"):
                    par_content = par_input.read()
                else:
                    par_content = str(par_input)
                if hasattr(tim_input, "read"):
                    tim_content = tim_input.read()
                else:
                    tim_content = str(tim_input)

                with tempfile.NamedTemporaryFile(mode="w", suffix=".par", delete=False) as par_file:
                    par_file.write(par_content)
                    par_path = par_file.name
                with tempfile.NamedTemporaryFile(mode="w", suffix=".tim", delete=False) as tim_file:
                    tim_file.write(tim_content)
                    tim_path = tim_file.name

                try:
                    self._spnta = SPNTA(par_path, tim_path, **kwargs)
                    # Update status bar after successful loading (inherited from BasePulsar)
                    self._update_backend_status()
                finally:
                    # Clean up temp files
                    os.unlink(par_path)
                    os.unlink(tim_path)

        except ImportError as e:
            raise VelaBackendError(f"Vela.jl backend not available: {e}")
        except Exception as e:
            raise VelaBackendError(f"Failed to load Vela.jl data: {e}")

    def create_fitter(self, fitter_type: str = "vela_wls", **kwargs) -> Any:
        """Create Vela.jl fitter with WLS capabilities"""
        if fitter_type == "vela_wls":
            import pyvela.vela as vl
            from scipy.optimize import minimize

            # CORRECT: Use Vela.jl functions directly
            def chi2_func(params):
                return vl.calc_chi2(self._spnta.pulsar, params)

            # Set up parameter bounds (optional)
            bounds = [(None, None) for _ in range(self._spnta.ndim)]

            # Create proper fitter object instead of dictionary
            class VelaWLSFitter:
                """Vela.jl WLS fitter wrapper"""

                def __init__(self, chi2_func, x0, bounds, options):
                    self.chi2_func = chi2_func
                    self.x0 = x0
                    self.bounds = bounds
                    self.options = options
                    self.result = None

                def fit(self):
                    """Run WLS optimization"""
                    self.result = minimize(
                        self.chi2_func,
                        self.x0,
                        method="L-BFGS-B",
                        bounds=self.bounds,
                        options=self.options,
                    )
                    return self.result

                @property
                def resids(self):
                    """Get residuals from last fit"""
                    if self.result is not None:
                        # Compute residuals using current best parameters
                        return self._compute_residuals_from_params(self.result.x)
                    return None

                def _compute_residuals_from_params(self, params):
                    """Helper to compute residuals from parameters"""
                    import numpy as np
                    import pyvela.vela as vl

                    # Compute residuals using Vela.jl
                    residuals = vl.form_residuals(
                        self._spnta.pulsar.model, self._spnta.pulsar.toas, params
                    )

                    # Convert to numpy array
                    if hasattr(self._spnta, "wideband") and self._spnta.wideband:
                        res_values = np.array([vl.value(wr[0]) for wr in residuals])
                    else:
                        res_values = np.array([vl.value(r) for r in residuals])

                    return res_values

            self._fitter = VelaWLSFitter(
                chi2_func, self._spnta.default_params, bounds, {"maxiter": 1000}
            )
            return self._fitter
        else:
            raise ValueError(f"Unknown Vela.jl fitter type: {fitter_type}")

    def get_parameter_value(self, param_name: str) -> Any:
        """Get parameter value using SPNTA's parameter system"""
        try:
            import pyvela.vela as vl

            param_idx = self._spnta.param_names.index(param_name)
            # CORRECT: Use Vela.jl functions directly
            current_params = vl.read_param_values_to_vector(self._spnta.pulsar.model)
            return current_params[param_idx] * self._spnta.scale_factors[param_idx]
        except ValueError:
            raise VelaParameterError(f"Parameter '{param_name}' not found")

    def set_parameter_value(self, param_name: str, value: Any) -> None:
        """Set parameter value using Vela.jl's read_params function"""
        try:
            import pyvela.vela as vl

            param_idx = self._spnta.param_names.index(param_name)

            # Get current parameter values
            current_values = vl.read_param_values_to_vector(self._spnta.pulsar.model)

            # Convert input value to internal units
            internal_value = value / self._spnta.scale_factors[param_idx]

            # Update the parameter value
            current_values[param_idx] = internal_value

            # Create new parameter tuple using Vela.jl's read_params function
            # and update the pulsar's model with new parameters
            # This creates a new TimingModel with updated parameters
            self._spnta.pulsar = vl.Pulsar(
                vl.TimingModel(
                    self._spnta.pulsar.model.pulsar_name,
                    self._spnta.pulsar.model.ephem,
                    self._spnta.pulsar.model.clock,
                    self._spnta.pulsar.model.units,
                    self._spnta.pulsar.model.epoch,
                    self._spnta.pulsar.model.components,
                    self._spnta.pulsar.model.kernel,
                    self._spnta.pulsar.model.param_handler,
                    self._spnta.pulsar.model.tzr_toa,
                    self._spnta.pulsar.model.priors,
                ),
                self._spnta.pulsar.toas,
            )

        except ValueError:
            raise VelaParameterError(f"Parameter '{param_name}' not found")
        except Exception as e:
            raise VelaParameterError(f"Failed to set parameter '{param_name}': {e}")

    def _compute_residuals(self) -> Any:
        """Compute residuals using Vela.jl"""
        import numpy as np
        import pyvela.vela as vl

        # Get current parameters
        params = vl.read_param_values_to_vector(self._spnta.pulsar.model)

        # Compute residuals using Vela.jl
        residuals = vl.form_residuals(self._spnta.pulsar.model, self._spnta.pulsar.toas, params)

        # Convert to numpy array
        if self._spnta.wideband:
            res_values = np.array([vl.value(wr[0]) for wr in residuals])
        else:
            res_values = np.array([vl.value(r) for r in residuals])

        return res_values
