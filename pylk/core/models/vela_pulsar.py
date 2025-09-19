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

import astropy.units as u

from .base_pulsar import BasePulsar
from .exceptions import PulsarBackendError, PulsarParameterError
from .fitter_base import BaseFitter


class VelaPulsar(BasePulsar):
    """
    Vela.jl backend implementation following BasePulsar interface.

    This class provides a high-performance Julia-based pulsar timing backend
    using the Vela.jl package via pyvela. It implements all BasePulsar abstract
    methods with elegant parameter management, enhanced error handling, and
    units preservation.

    Key Features:
    - Direct parameter access via maxpost_params for simplicity
    - Comprehensive error handling with recovery suggestions
    - Full units preservation throughout all operations
    - WLS (Weighted Least Squares) fitting capabilities

    Example:
        >>> from pylk.core.models.vela_pulsar import VelaPulsar
        >>> pulsar = VelaPulsar("pulsar.par", "pulsar.tim")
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
        """Initialize with Vela.jl backend using pyvela.SPNTA"""
        # Set backend information for status display
        kwargs["backend_name"] = "Vela.jl"
        kwargs["backend_type"] = "High-Performance Julia Backend"

        self._spnta = None
        self._fitter = None
        self._residuals = None

        # Parameter management - direct access to maxpost_params

        # Call parent constructor which handles status manager and load_data
        super().__init__(par_file, tim_file, **kwargs)

    def _validate_parameter_exists(self, param_name: str, value: Any = None) -> None:
        """
        Validate parameter exists in Vela.jl model.

        Args:
            param_name: Name of the parameter to validate
            value: Optional value for context in error messages

        Raises:
            PulsarParameterError: If parameter doesn't exist in model
        """
        if not hasattr(self, "_spnta") or self._spnta is None:
            raise PulsarParameterError(
                "Vela.jl model not loaded", param_name=param_name, value=value, backend="Vela.jl"
            )

        if param_name not in list(self._spnta.param_names):
            available_params = list(self._spnta.param_names)[:3]
            available_str = ", ".join(available_params)
            if len(self._spnta.param_names) > 3:
                available_str += f" ... and {len(self._spnta.param_names) - 3} more"

            raise PulsarParameterError(
                f"Parameter '{param_name}' not found. Available: {available_str}",
                param_name=param_name,
                value=value,
                backend="Vela.jl",
            )

    def _validate_parameter_batch(self, params: Dict[str, Any]) -> None:
        """
        Validate batch parameter operations for Vela.jl.

        Args:
            params: Dictionary of parameter names to values

        Raises:
            PulsarParameterError: If any parameter is invalid
        """
        if not hasattr(self, "_spnta") or self._spnta is None:
            raise PulsarParameterError("Vela.jl model not loaded", backend="Vela.jl")

        # Validate all parameters exist
        invalid_params = [
            name for name in params.keys() if name not in list(self._spnta.param_names)
        ]
        if invalid_params:
            raise PulsarParameterError(f"Parameters not found: {invalid_params}", backend="Vela.jl")

        # Validate all values
        for param_name, value in params.items():
            self._validate_parameter_value(param_name, value)

    @property
    def model(self) -> Any:
        """Direct access to Vela.jl TimingModel via SPNTA"""
        if self._spnta is None:
            return None

        # Create a wrapper that provides the expected interface
        class VelaModelWrapper:
            def __init__(self, spnta):
                self._spnta = spnta

            @property
            def params(self):
                """List of parameter names"""
                return list(self._spnta.param_names)

            @property
            def fittable_params(self):
                """List of fittable parameter names"""
                return list(self._spnta.param_names)

            def __getattr__(self, name):
                """Delegate other attributes to the underlying SPNTA"""
                return getattr(self._spnta, name)

        return VelaModelWrapper(self._spnta)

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
        if self._spnta is None:
            return None

        # Create a wrapper that provides the expected interface
        class VelaTOAsWrapper:
            def __init__(self, spnta):
                self._spnta = spnta

            @property
            def ntoas(self):
                """Number of TOAs"""
                return len(self._spnta.toas)

            def get_mjds(self):
                """Get MJDs as numpy array"""
                return self._spnta.mjds

            def get_errors(self):
                """Get TOA errors as numpy array"""
                return self._spnta.scaled_toa_unceritainties

            def __getattr__(self, name):
                """Delegate other attributes to the underlying SPNTA"""
                return getattr(self._spnta, name)

        return VelaTOAsWrapper(self._spnta)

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
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO],
        **kwargs,
    ) -> None:
        """
        Load pulsar timing data

        This method automatically detects the input type and handles it appropriately:
        - str/Path: Treats as file path and loads from filesystem
        - StringIO: Treats as file content and uses temporary files

        Args:
            par_file: Parameter file (par file) as string, Path, or StringIO
            tim_file: Timing file (tim file) as string, Path, or StringIO
            **kwargs: Additional arguments passed to SPNTA constructor

        Raises:
            PulsarBackendError: If Vela.jl is not available or data loading fails
            FileNotFoundError: If par/tim files don't exist (when using file paths)
            PermissionError: If files are not readable (when using file paths)

        Example:
            >>> # Load from files
            >>> pulsar.load_data("pulsar.par", "pulsar.tim")
            >>> # Load from content
            >>> from io import StringIO
            >>> par_content = StringIO("PSR J1234+5678\nF0 100.0")
            >>> tim_content = StringIO("FORMAT 1\n...")
            >>> pulsar.load_data(par_content, tim_content)
        """
        try:
            from pyvela import SPNTA

            # Remove pylk-specific kwargs before passing to SPNTA
            spnta_kwargs = {
                k: v
                for k, v in kwargs.items()
                if k not in ["status_manager", "backend_name", "backend_type"]
            }

            # Use duck typing to determine input type
            if isinstance(par_file, StringIO) or hasattr(par_file, "read"):
                # StringIO or file-like object - treat as content, write to temp files
                if hasattr(par_file, "read"):
                    par_content = par_file.read()
                else:
                    par_content = par_file.getvalue()
                if hasattr(tim_file, "read"):
                    tim_content = tim_file.read()
                else:
                    tim_content = tim_file.getvalue()

                with tempfile.NamedTemporaryFile(mode="w", suffix=".par", delete=False) as par_temp:
                    par_temp.write(par_content)
                    par_path = par_temp.name
                with tempfile.NamedTemporaryFile(mode="w", suffix=".tim", delete=False) as tim_temp:
                    tim_temp.write(tim_content)
                    tim_path = tim_temp.name

                try:
                    self._spnta = SPNTA(par_path, tim_path, **spnta_kwargs)
                    self._update_backend_status()
                finally:
                    # Clean up temp files
                    os.unlink(par_path)
                    os.unlink(tim_path)
            else:
                # str or Path - treat as file path
                self._spnta = SPNTA(str(par_file), str(tim_file), **spnta_kwargs)
                self._update_backend_status()

        except ImportError as e:
            raise PulsarBackendError(
                f"Vela.jl backend not available: {e}",
                suggestion="Please install Vela.jl and pyvela: pip install pyvela",
                backend="Vela.jl",
            )
        except FileNotFoundError as e:
            raise PulsarBackendError(
                f"File not found: {e}",
                suggestion="Please check that par and tim files exist and are accessible",
                backend="Vela.jl",
            )
        except PermissionError as e:
            raise PulsarBackendError(
                f"Permission denied: {e}",
                suggestion="Please check file permissions and try again",
                backend="Vela.jl",
            )
        except Exception as e:
            raise PulsarBackendError(
                f"Failed to load Vela.jl data: {e}",
                suggestion="Please check that par and tim files are valid and Vela.jl is properly installed",
                backend="Vela.jl",
            )

    def create_fitter(self, fitter_type: str = "vela_wls", **kwargs) -> Any:
        """
        Create Vela.jl fitter with WLS (Weighted Least Squares) capabilities.

        This method creates a fitter object that can be used to optimize pulsar
        timing parameters using scipy.optimize.minimize with L-BFGS-B method.
        The fitter automatically syncs the model if parameters have been modified.

        Args:
            fitter_type: Type of fitter to create (currently only "vela_wls" supported)
            **kwargs: Additional arguments (currently unused)

        Returns:
            VelaWLSFitter: A fitter object with fit() method

        Raises:
            ValueError: If fitter_type is not supported
            PulsarBackendError: If model synchronization fails

        Example:
            >>> fitter = pulsar.create_fitter()
            >>> result = fitter.fit()
            >>> if result.success:
            ...     print(f"Optimization successful: chi2 = {result.fun}")
            ... else:
            ...     print(f"Optimization failed: {result.message}")
        """
        # Model is always up to date with immediate parameter updates

        if fitter_type == "vela_wls":
            import pyvela.vela as vl

            # CORRECT: Use Vela.jl functions directly
            def chi2_func(params):
                return vl.calc_chi2(self._spnta.pulsar, params)

            # Set up parameter bounds (optional)
            # NOTE: bounds is not used right now. Let's pass it to the
            #       VelaWLSFitter class, so we can use it later
            # bounds = [(None, None) for _ in range(self._spnta.ndim)]

            # Create standardized fitter wrapper
            class VelaWLSFitter(BaseFitter):
                """Standardized Vela.jl WLS fitter wrapper"""

                def __init__(self, chi2_func, x0, spnta, model, toas):
                    super().__init__(model, toas)
                    self.chi2_func = chi2_func
                    self.x0 = x0
                    self._spnta = spnta

                def fit(self) -> Dict[str, Any]:
                    """Run WLS optimization with standardized return format"""
                    try:
                        from scipy.optimize import minimize

                        result = minimize(
                            self.chi2_func, self.x0, method="L-BFGS-B", options={"maxiter": 1000}
                        )

                        if not result.success:
                            raise PulsarBackendError(
                                f"Optimization failed: {result.message}",
                                suggestion="Try different initial parameters or check model validity",
                                backend="Vela.jl",
                            )

                        # Update model with optimized parameters
                        self._update_model(result.x)

                        # Store residuals
                        self._resids = self._compute_residuals_from_params(result.x)

                        # Return standardized result format
                        self.result = {
                            "success": result.success,
                            "message": result.message,
                            "fun": result.fun,
                            "nfev": result.nfev,
                            "nit": result.nit,
                            "parameters": self._get_parameter_values(),
                            "statistics": self._get_fit_statistics(),
                        }

                        return self.result

                    except PulsarBackendError:
                        # Re-raise our custom errors
                        raise
                    except Exception as e:
                        raise PulsarBackendError(
                            f"Fitting failed: {e}",
                            suggestion="Check that Vela.jl is properly installed and model is valid",
                            backend="Vela.jl",
                        )

                def _get_parameter_values(self) -> Dict[str, Any]:
                    """Get current parameter values"""
                    try:
                        import pyvela.vela as vl

                        current_params = vl.read_param_values_to_vector(self._spnta.pulsar.model)
                        param_values = {}
                        for i, param_name in enumerate(self._spnta.param_names):
                            param_values[param_name] = (
                                current_params[i] * self._spnta.scale_factors[i]
                            )
                        return param_values
                    except Exception:
                        return {}

                def _get_fit_statistics(self) -> Dict[str, Any]:
                    """Get fit statistics"""
                    try:
                        import pyvela.vela as vl

                        current_params = vl.read_param_values_to_vector(self._spnta.pulsar.model)
                        chi2 = vl.calc_chi2(self._spnta.pulsar, current_params)
                        return {
                            "chi2": chi2,
                            "dof": self._spnta.ndim,
                            "reduced_chi2": chi2 / self._spnta.ndim if self._spnta.ndim > 0 else 0,
                        }
                    except Exception:
                        return {"chi2": None, "dof": None, "reduced_chi2": None}

                def _update_model(self, params):
                    """Update model with optimized parameters"""
                    try:
                        import pyvela.vela as vl

                        # Update SPNTA with optimized parameters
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

                        # Compute residuals with optimized parameters
                        self._residuals = self._compute_residuals_from_params(params)

                    except Exception as e:
                        raise PulsarBackendError(
                            f"Failed to update model with optimized parameters: {e}",
                            suggestion="Model may be in an inconsistent state",
                            backend="Vela.jl",
                        )

                def _compute_residuals_from_params(self, params):
                    """Helper to compute residuals from parameters"""
                    try:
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

                    except Exception as e:
                        raise PulsarBackendError(
                            f"Failed to compute residuals: {e}",
                            suggestion="Check that model and TOAs are valid",
                            backend="Vela.jl",
                        )

            self._fitter = VelaWLSFitter(
                chi2_func, self._spnta.default_params, self._spnta, self.model, self.toas
            )
            return self._fitter
        else:
            raise ValueError(f"Unknown Vela.jl fitter type: {fitter_type}")

    def get_parameter_value(self, param_name: str) -> Any:
        """Get parameter value directly from maxpost_params"""
        # Use enhanced validation from BasePulsar
        self._validate_parameter_exists(param_name)

        try:
            param_idx = list(self._spnta.param_names).index(param_name)
            value = self._spnta.maxpost_params[param_idx] * self._spnta.scale_factors[param_idx]

            # Create Quantity with appropriate units
            units = self._spnta.param_units[param_idx]
            if units == "1":
                return value * u.dimensionless_unscaled
            else:
                return value * u.Unit(units)

        except Exception as e:
            raise PulsarParameterError(
                f"Failed to read parameter '{param_name}': {e}",
                param_name=param_name,
                backend="Vela.jl",
            )

    def set_parameter_value(self, param_name: str, value: Any) -> None:
        """Set parameter value with validation and immediate update"""
        # Use enhanced validation from BasePulsar
        self._validate_parameter_exists(param_name, value)
        self._validate_parameter_value(param_name, value)

        try:
            param_idx = list(self._spnta.param_names).index(param_name)

            # Convert value to internal units if it's a Quantity
            if hasattr(value, "unit"):
                # Convert to internal units
                units = self._spnta.param_units[param_idx]
                if units == "1":
                    internal_value = value.to(u.dimensionless_unscaled)
                else:
                    internal_value = value.to(u.Unit(units))
            else:
                # Assume value is already in internal units
                internal_value = value

            # Apply scale factor to get the value that goes into maxpost_params
            # For maxpost_params, we need the raw numeric value
            if hasattr(internal_value, "value"):
                scaled_value = internal_value.value / self._spnta.scale_factors[param_idx]
            else:
                scaled_value = internal_value / self._spnta.scale_factors[param_idx]

            # Update the parameter directly in maxpost_params
            self._spnta.maxpost_params[param_idx] = scaled_value

        except Exception as e:
            raise PulsarParameterError(
                f"Failed to set parameter '{param_name}': {e}",
                param_name=param_name,
                value=value,
                backend="Vela.jl",
            )

    def get_free_parameters(self) -> Dict[str, Any]:
        """Get dictionary of free parameters with their values"""
        try:
            # All parameters are considered "free" in Vela.jl
            free_param_names = self._spnta.param_names

            # Fetch all parameters directly from maxpost_params
            free_params = {}
            for param_name in free_param_names:
                free_params[param_name] = self.get_parameter_value(param_name)

            return free_params

        except Exception as e:
            raise PulsarParameterError(f"Failed to get free parameters: {e}", backend="Vela.jl")

    def set_free_parameters(self, params: Dict[str, Any]) -> None:
        """Set free parameters in the model with validation and immediate update"""
        try:
            # Use enhanced batch validation from BasePulsar
            self._validate_parameter_batch(params)

            # Update all parameters immediately
            for param_name, value in params.items():
                self.set_parameter_value(param_name, value)

        except PulsarParameterError:
            # Re-raise our custom errors
            raise
        except Exception as e:
            raise PulsarParameterError(f"Failed to set free parameters: {e}", backend="Vela.jl")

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

        # Calculate RMS in microseconds - preserve units
        if "res" in data:
            import numpy as np

            res_values = data["res"]
            # Preserve units in RMS calculation
            rms_quantity = np.sqrt(np.mean(res_values**2))
            data["rms_us"] = rms_quantity  # Keep as Quantity with units
        else:
            data["rms_us"] = 0.0 * u.us  # Default with units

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
            raise PulsarBackendError(
                f"Failed to compute residuals: {e}",
                suggestion="Check that Vela.jl is properly installed and model is valid",
                backend="Vela.jl",
            )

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
