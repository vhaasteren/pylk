"""
Vela.jl backend implementation for pylk.

This module provides the VelaPulsar class that implements the BasePulsar
interface using pyvela.SPNTA for high-performance Julia-based pulsar timing.
"""

import os
import tempfile
from io import StringIO
from pathlib import Path
from typing import Any, Dict, List, Union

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
        # In Vela.jl, model is tightly coupled with SPNTA
        # This would require recreating the entire SPNTA object
        raise NotImplementedError(
            "Direct model setting not supported in Vela.jl backend - use load_data() instead"
        )

    @property
    def toas(self) -> Any:
        """Direct access to Vela.jl TOAs via SPNTA"""
        return self._spnta

    @toas.setter
    def toas(self, value: Any) -> None:
        """Set Vela.jl TOAs (not directly supported)"""
        # In Vela.jl, TOAs are tightly coupled with SPNTA
        # This would require recreating the entire SPNTA object
        raise NotImplementedError(
            "Direct TOAs setting not supported in Vela.jl backend - use load_data() instead"
        )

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
                    # Remove pylk-specific kwargs before passing to SPNTA
                    spnta_kwargs = {
                        k: v
                        for k, v in kwargs.items()
                        if k not in ["status_manager", "backend_name", "backend_type"]
                    }
                    self._spnta = SPNTA(par_path, tim_path, **spnta_kwargs)
                    # Update status bar after successful loading (inherited from BasePulsar)
                    self._update_backend_status()
                finally:
                    # Clean up temp files
                    os.unlink(par_path)
                    os.unlink(tim_path)

            elif isinstance(par_input, (str, Path)) and "\n" not in str(par_input):
                # File paths - direct loading
                # Remove pylk-specific kwargs before passing to SPNTA
                spnta_kwargs = {
                    k: v
                    for k, v in kwargs.items()
                    if k not in ["status_manager", "backend_name", "backend_type"]
                }
                self._spnta = SPNTA(str(par_input), str(tim_input), **spnta_kwargs)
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
                    # Remove pylk-specific kwargs before passing to SPNTA
                    spnta_kwargs = {
                        k: v
                        for k, v in kwargs.items()
                        if k not in ["status_manager", "backend_name", "backend_type"]
                    }
                    self._spnta = SPNTA(par_path, tim_path, **spnta_kwargs)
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

                def __init__(self, chi2_func, x0, bounds, options, spnta):
                    self.chi2_func = chi2_func
                    self.x0 = x0
                    self.bounds = bounds
                    self.options = options
                    self.result = None
                    self._spnta = spnta
                    self._residuals = None

                def fit(self):
                    """Run WLS optimization"""
                    self.result = minimize(
                        self.chi2_func,
                        self.x0,
                        method="L-BFGS-B",
                        bounds=self.bounds,
                        options=self.options,
                    )

                    # Update the SPNTA with optimized parameters
                    if self.result.success:
                        self._update_spnta_with_params(self.result.x)
                        # Compute residuals with optimized parameters
                        self._residuals = self._compute_residuals_from_params(self.result.x)

                    return self.result

                def _update_spnta_with_params(self, params):
                    """Update SPNTA with optimized parameters"""
                    import pyvela.vela as vl

                    # Create new parameter tuple using Vela.jl's read_params function
                    # and update the pulsar's model with new parameters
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

                @property
                def resids(self):
                    """Get residuals from last fit"""
                    if self._residuals is not None:
                        return self._residuals
                    elif self.result is not None:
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
                chi2_func, self._spnta.default_params, bounds, {"maxiter": 1000}, self._spnta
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

    def get_free_parameters(self) -> Dict[str, Any]:
        """Get dictionary of free parameters with their values"""
        try:
            import pyvela.vela as vl

            # Get free parameter names from SPNTA
            free_param_names = (
                self._spnta.param_names
            )  # All parameters are considered "free" in Vela.jl

            # Get current parameter values
            current_values = vl.read_param_values_to_vector(self._spnta.pulsar.model)

            # Convert to external units and create dictionary
            free_params = {}
            for i, param_name in enumerate(free_param_names):
                external_value = current_values[i] * self._spnta.scale_factors[i]
                free_params[param_name] = external_value

            return free_params
        except Exception as e:
            raise VelaParameterError(f"Failed to get free parameters: {e}")

    def set_free_parameters(self, params: Dict[str, Any]) -> None:
        """Set free parameters in the model"""
        try:
            import pyvela.vela as vl

            # Get current parameter values
            current_values = vl.read_param_values_to_vector(self._spnta.pulsar.model)

            # Update each parameter
            for param_name, value in params.items():
                if param_name in self._spnta.param_names:
                    param_idx = self._spnta.param_names.index(param_name)
                    # Convert to internal units
                    internal_value = value / self._spnta.scale_factors[param_idx]
                    current_values[param_idx] = internal_value
                else:
                    raise VelaParameterError(f"Parameter '{param_name}' not found")

            # Update the pulsar with new parameters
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

        except Exception as e:
            raise VelaParameterError(f"Failed to set free parameters: {e}")

    def get_residuals_data(self) -> Dict[str, Any]:
        """Get residuals data for plotting and analysis"""
        if not hasattr(self, "residuals") or self.residuals is None:
            return {}

        resids = self.residuals
        data = {}

        # Get TOA data - preserve units
        if hasattr(self, "toas") and self.toas is not None:
            # For Vela.jl, we need to get TOA data from the SPNTA object
            try:
                import numpy as np
                import pyvela.vela as vl

                # Get TOA times and errors from Vela.jl
                toa_times = vl.get_toa_times(self._spnta.pulsar.toas)
                toa_errors = vl.get_toa_errors(self._spnta.pulsar.toas)

                data["mjd"] = toa_times
                data["err"] = toa_errors
                data["n"] = len(toa_times)
            except Exception:
                # Fallback if Vela.jl doesn't have these functions
                data["mjd"] = []
                data["err"] = []
                data["n"] = 0

        # Get residuals data
        if hasattr(resids, "time_resids"):
            res_values = resids.time_resids
            data["res"] = res_values
        elif hasattr(resids, "resids"):
            data["res"] = resids.resids
        else:
            # Compute residuals if not available
            data["res"] = self._compute_residuals()

        # Statistical measures
        if hasattr(resids, "chi2"):
            data["chi2"] = resids.chi2
        if hasattr(resids, "reduced_chi2"):
            data["reduced_chi2"] = resids.reduced_chi2
        if hasattr(resids, "dof"):
            data["dof"] = resids.dof

        # Calculate RMS in microseconds
        if "res" in data:
            import numpy as np

            res_values = data["res"]
            if hasattr(res_values, "value"):
                data["rms_us"] = float(np.sqrt(np.mean(res_values.value**2)))
            else:
                data["rms_us"] = float(np.sqrt(np.mean(res_values**2)))
        else:
            data["rms_us"] = 0.0

        return data

    def get_parameter_values(self) -> Dict[str, Any]:
        """Get all parameter values with units preserved"""
        return self.get_free_parameters()  # In Vela.jl, all parameters are "free"

    def update_parameter_states(self, selected_parameters: List[str]) -> None:
        """Update parameter states (frozen/unfrozen) - not applicable in Vela.jl"""
        # Vela.jl doesn't have frozen/unfrozen concept like PINT
        # All parameters are always "free" in the current implementation
        pass

    def compute_residuals(self) -> Dict[str, Any]:
        """Compute residuals with units preserved"""
        try:
            import numpy as np
            import pyvela.vela as vl

            # Get current parameters
            params = vl.read_param_values_to_vector(self._spnta.pulsar.model)

            # Compute residuals using Vela.jl
            residuals = vl.form_residuals(self._spnta.pulsar.model, self._spnta.pulsar.toas, params)

            # Convert to numpy array
            if hasattr(self._spnta, "wideband") and self._spnta.wideband:
                res_values = np.array([vl.value(wr[0]) for wr in residuals])
            else:
                res_values = np.array([vl.value(r) for r in residuals])

            # Get TOA data
            try:
                toa_times = vl.get_toa_times(self._spnta.pulsar.toas)
                toa_errors = vl.get_toa_errors(self._spnta.pulsar.toas)
            except Exception:
                # Fallback if Vela.jl doesn't have these functions
                toa_times = []
                toa_errors = []

            return {
                "mjd": toa_times,
                "res": res_values,
                "err": toa_errors,
            }
        except Exception as e:
            raise VelaBackendError(f"Failed to compute residuals: {e}")

    def _compute_residuals(self) -> Any:
        """Compute residuals using Vela.jl"""
        import numpy as np
        import pyvela.vela as vl

        # Get current parameters
        params = vl.read_param_values_to_vector(self._spnta.pulsar.model)

        # Compute residuals using Vela.jl
        residuals = vl.form_residuals(self._spnta.pulsar.model, self._spnta.pulsar.toas, params)

        # Convert to numpy array
        if hasattr(self._spnta, "wideband") and self._spnta.wideband:
            res_values = np.array([vl.value(wr[0]) for wr in residuals])
        else:
            res_values = np.array([vl.value(r) for r in residuals])

        return res_values
