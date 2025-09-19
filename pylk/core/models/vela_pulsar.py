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
    - Native pyvela object access for IPython kernel exposure
    - Thin wrapper design maintaining backend independence

    Native Object Access (for IPython kernel exposure):
    - pulsar.spnta: Direct access to pyvela.SPNTA object
    - pulsar.model: Direct access to native Vela.jl model object
    - pulsar.toas: Direct access to native Vela.jl TOAs object
    - pulsar.fitter: Direct access to VelaWLSFitter object
    - pulsar.residuals: Direct access to residuals object

    Backward Compatibility:
    - pulsar.model_wrapper: PINT-compatible wrapper for model
    - pulsar.toas_wrapper: PINT-compatible wrapper for TOAs

    Example:
        >>> from pylk.core.models.vela_pulsar import VelaPulsar
        >>> pulsar = VelaPulsar("pulsar.par", "pulsar.tim")
        >>> f0 = pulsar.get_parameter_value("F0")
        >>> pulsar.set_parameter_value("F0", 200.0)
        >>> fitter = pulsar.create_fitter()
        >>> result = fitter.fit()

        # Native object access for IPython kernel
        >>> spnta = pulsar.spnta  # Direct pyvela.SPNTA access
        >>> model = pulsar.model  # Native Vela.jl model
        >>> toas = pulsar.toas    # Native Vela.jl TOAs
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
    def spnta(self) -> Any:
        """Direct access to native pyvela.SPNTA object for IPython kernel exposure"""
        return self._spnta

    @property
    def model(self) -> Any:
        """Direct access to native Vela.jl model object for IPython kernel exposure"""
        if self._spnta is None:
            return None

        # Create a wrapper that provides both native access and expected interface
        class VelaNativeModelWrapper:
            def __init__(self, spnta, vela_pulsar):
                self._spnta = spnta
                self._native_model = spnta.pulsar.model
                self._vela_pulsar = vela_pulsar

            def __getitem__(self, param_name):
                """Get parameter by name (subscriptable interface)"""
                return self._create_parameter_object(param_name, self._vela_pulsar)

            @property
            def params(self):
                """List of parameter names - required by PulsarModel"""
                return list(self._spnta.param_names)

            @property
            def fittable_params(self):
                """List of fittable parameter names - required by PulsarModel"""
                return list(self._spnta.param_names)  # In Vela.jl, all parameters are fittable

            @property
            def free_params(self):
                """List of free parameter names - required by BasePulsar"""
                return list(self._spnta.param_names)  # In Vela.jl, all parameters are free

            @free_params.setter
            def free_params(self, value):
                """Set free parameters (no-op in Vela.jl as all parameters are always free)"""
                # In Vela.jl, all parameters are always "free" - this is a no-op
                pass

            @property
            def components(self):
                """Model components using PINT model structure"""
                # Use the actual PINT model components if available
                if hasattr(self._spnta, "model_pint") and self._spnta.model_pint is not None:
                    return self._spnta.model_pint.components
                else:
                    # Fallback to simple structure if PINT model not available
                    class VelaComponent:
                        def __init__(self, param_names):
                            self.params = param_names

                    return {"timing": VelaComponent(list(self._spnta.param_names))}

            def __getattr__(self, name):
                """Handle individual parameter access and delegate other attributes"""
                # If it's a parameter name, return a mock parameter object
                if name in self._spnta.param_names:
                    return self._create_parameter_object(name, self._vela_pulsar)

                # Otherwise delegate to the native model object
                return getattr(self._native_model, name)

            def _create_parameter_object(self, param_name, vela_pulsar):
                """Create a mock parameter object for GUI compatibility"""

                class VelaParameterObject:
                    def __init__(self, spnta, param_name, vela_pulsar):
                        self._spnta = spnta
                        self._param_name = param_name
                        self._param_idx = list(spnta.param_names).index(param_name)
                        self._vela_pulsar = vela_pulsar

                    @property
                    def frozen(self):
                        """Parameters are not frozen in Vela.jl"""
                        return False

                    @frozen.setter
                    def frozen(self, value):
                        """Set frozen state (ignored in Vela.jl)"""
                        # Vela.jl doesn't support frozen parameters, so we ignore this
                        pass

                    @property
                    def quantity(self):
                        """Get parameter value as Quantity"""
                        return self._vela_pulsar._convert_from_internal_units(
                            self._spnta.maxpost_params[self._param_idx],
                            self._spnta.param_units[self._param_idx],
                            self._spnta.scale_factors[self._param_idx],
                        )

                    @quantity.setter
                    def quantity(self, value):
                        """Set parameter value from Quantity"""
                        internal_value = self._vela_pulsar._convert_to_internal_units(
                            value,
                            self._spnta.param_units[self._param_idx],
                            self._spnta.scale_factors[self._param_idx],
                        )
                        self._spnta.maxpost_params[self._param_idx] = internal_value

                    @property
                    def units(self):
                        """Get parameter units"""
                        return self._spnta.param_units[self._param_idx]

                    @property
                    def uncertainty(self):
                        """Parameter uncertainty (not available in Vela.jl)"""
                        return None

                    @uncertainty.setter
                    def uncertainty(self, value):
                        """Set parameter uncertainty (ignored in Vela.jl)"""
                        # Vela.jl doesn't track parameter uncertainties, so we ignore this
                        pass

                    @property
                    def description(self):
                        """Parameter description"""
                        return f"Vela.jl parameter: {self._param_name}"

                return VelaParameterObject(self._spnta, param_name, vela_pulsar)

        return VelaNativeModelWrapper(self._spnta, self)

    @property
    def model_wrapper(self) -> Any:
        """PINT-compatible wrapper for Vela.jl TimingModel (backward compatibility)"""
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

            @property
            def free_params(self):
                """List of free parameter names (same as fittable_params in Vela.jl)"""
                return list(self._spnta.param_names)

            @free_params.setter
            def free_params(self, value):
                """Set free parameters (no-op in Vela.jl as all parameters are always free)"""
                # In Vela.jl, all parameters are always "free" - this is a no-op
                pass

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
        """Direct access to native Vela.jl TOAs object for IPython kernel exposure"""
        if self._spnta is None:
            return None

        # Create a wrapper that provides both native access and expected interface
        class VelaNativeTOAsWrapper:
            def __init__(self, spnta):
                self._spnta = spnta
                self._native_toas = spnta.pulsar.toas

            @property
            def ntoas(self):
                """Number of TOAs - required by PulsarModel"""
                return len(self._native_toas)

            def __getattr__(self, name):
                """Delegate all other attributes to the native TOAs object"""
                return getattr(self._native_toas, name)

        return VelaNativeTOAsWrapper(self._spnta)

    @property
    def toas_wrapper(self) -> Any:
        """PINT-compatible wrapper for Vela.jl TOAs (backward compatibility)"""
        if self._spnta is None:
            return None

        # Create a wrapper that provides the expected interface
        class VelaTOAsWrapper:
            def __init__(self, spnta):
                self._spnta = spnta

            @property
            def ntoas(self):
                """Number of TOAs"""
                return len(self._spnta.pulsar.toas)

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
                finally:
                    # Clean up temp files
                    os.unlink(par_path)
                    os.unlink(tim_path)
            else:
                # str or Path - treat as file path
                self._spnta = SPNTA(str(par_file), str(tim_file), **spnta_kwargs)

                # Vela.jl parameter conversion is handled internally by pyvela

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

        if fitter_type in ["vela_wls", "WLSFitter", "wls"]:
            import pyvela.vela as vl

            # CORRECT: Use Vela.jl's calc_lnlike function directly
            def chi2_func(unit_cube_params):
                # Transform unit cube parameters to actual parameter space
                # Vela.jl expects parameters in the transformed space, not unit cube
                transformed_params = self._spnta.prior_transform(unit_cube_params)

                # Use Vela.jl's calc_lnlike function (negative log-likelihood)
                # We minimize -lnlike to maximize likelihood
                return -vl.vl.calc_lnlike(self._spnta.pulsar, transformed_params)

            # Vela.jl uses unit cube [0,1] for optimization
            # All parameters are bounded to [0,1] in the unit cube space
            bounds = [(0.0, 1.0) for _ in range(self._spnta.ndim)]

            # Create standardized fitter wrapper
            class VelaWLSFitter(BaseFitter):
                """Standardized Vela.jl WLS fitter wrapper"""

                def __init__(self, chi2_func, x0, spnta, model, toas, bounds=None):
                    super().__init__(model, toas)
                    self.chi2_func = chi2_func
                    self.x0 = x0
                    self._spnta = spnta
                    self.bounds = bounds

                def fit(self) -> Dict[str, Any]:
                    """Run WLS optimization with standardized return format"""
                    import logging

                    logger = logging.getLogger(__name__)

                    try:
                        from scipy.optimize import minimize

                        logger.info(f"Starting Vela.jl fit with {len(self.x0)} parameters")
                        logger.debug(f"Initial unit cube values: {self.x0}")
                        logger.debug(f"Parameter bounds: {self.bounds}")

                        result = minimize(
                            self.chi2_func,
                            self.x0,
                            method="L-BFGS-B",
                            bounds=self.bounds,
                            options={"maxiter": 1000},
                        )

                        logger.info(f"Fit completed: success={result.success}, nfev={result.nfev}")
                        if not result.success:
                            logger.warning(f"Fit did not converge: {result.message}")
                            raise PulsarBackendError(
                                f"Optimization failed: {result.message}",
                                suggestion="Try different initial parameters or check model validity",
                                backend="Vela.jl",
                            )

                        # Update model with optimized parameters
                        self._update_model(result.x)

                        # Store residuals (already computed in _update_model)
                        self._resids = self._residuals

                        # Get final statistics
                        stats = self._get_fit_statistics()
                        logger.info(f"Final statistics: {stats}")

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
                            # Convert from internal units to common units using scale factors
                            param_value = current_params[i] / self._spnta.scale_factors[i]
                            # Convert to Astropy Quantity with proper units
                            param_values[param_name] = param_value * u.Unit(
                                self._spnta.param_units[i]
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

                def _update_model(self, unit_cube_params):
                    """Update model with optimized parameters"""
                    try:
                        # Transform unit cube parameters to actual parameter space
                        transformed_params = self._spnta.prior_transform(unit_cube_params)

                        # Update the maxpost_params with the optimized values
                        self._spnta.maxpost_params[:] = transformed_params

                        # Compute residuals with optimized parameters
                        self._residuals = self._compute_residuals_from_params(transformed_params)

                    except Exception as e:
                        raise PulsarBackendError(
                            f"Failed to update model with optimized parameters: {e}",
                            suggestion="Model may be in an inconsistent state",
                            backend="Vela.jl",
                        )

                def _compute_residuals_from_params(self, params):
                    """Compute residuals using Vela.jl's built-in time_residuals method"""
                    try:
                        # Use Vela.jl's time_residuals method directly
                        return self._spnta.time_residuals(params)

                    except Exception as e:
                        raise PulsarBackendError(
                            f"Failed to compute residuals: {e}",
                            suggestion="Check that model and TOAs are valid",
                            backend="Vela.jl",
                        )

            # Use default unit cube values (0.5 for all parameters)
            # This is the correct approach - Vela.jl optimization works in unit cube space
            initial_values = [0.5] * self._spnta.ndim

            self._fitter = VelaWLSFitter(
                chi2_func, initial_values, self._spnta, self.model, self.toas, bounds
            )
            return self._fitter
        else:
            raise ValueError(f"Unknown Vela.jl fitter type: {fitter_type}")

    def _convert_to_internal_units(
        self, value: Any, target_units: str, scale_factor: float
    ) -> float:
        """
        Convert value to internal units using Astropy's built-in mechanisms.

        This replaces the over-engineered custom unit handling.
        """
        if hasattr(value, "unit"):
            # Let Astropy handle the unit conversion
            target_unit = u.Unit(target_units) if target_units != "1" else u.dimensionless_unscaled
            converted = value.to(target_unit)
            return converted.value / scale_factor
        else:
            # Assume value is already in target units
            return value / scale_factor

    def _convert_from_internal_units(
        self, value: float, target_units: str, scale_factor: float
    ) -> u.Quantity:
        """
        Convert value from internal units to display units using Astropy.
        """
        display_value = value * scale_factor
        if target_units == "1":
            return display_value * u.dimensionless_unscaled
        else:
            return display_value * u.Unit(target_units)

    def get_parameter_value(self, param_name: str) -> Any:
        """Get parameter value with proper unit scaling"""
        # Use enhanced validation from BasePulsar
        self._validate_parameter_exists(param_name)

        try:
            param_idx = list(self._spnta.param_names).index(param_name)
            # Use simplified unit conversion
            return self._convert_from_internal_units(
                self._spnta.maxpost_params[param_idx],
                self._spnta.param_units[param_idx],
                self._spnta.scale_factors[param_idx],
            )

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

            # Use simplified unit conversion
            internal_value = self._convert_to_internal_units(
                value, self._spnta.param_units[param_idx], self._spnta.scale_factors[param_idx]
            )

            # Update the parameter directly in maxpost_params
            self._spnta.maxpost_params[param_idx] = internal_value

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
        """Get residuals data for plotting and analysis with proper units"""
        if self._spnta is not None:
            try:
                # Use compute_residuals() which returns proper Astropy quantities
                residuals = self.compute_residuals()

                # Extract data with units preserved
                data = {
                    "mjd": residuals["mjd"],  # Already has units (days)
                    "res": residuals["res"],  # Already has units (seconds)
                    "err": residuals["err"],  # Already has units (seconds)
                    "n": len(residuals["mjd"]),
                }

                # Get chi-squared and degrees of freedom
                try:
                    data["chi2"] = self._spnta.chi2(self._spnta.maxpost_params)
                    data["dof"] = data["n"] - len(self._spnta.param_names)  # n_obs - n_params
                except Exception:
                    # Fallback if chi2 calculation fails
                    data["chi2"] = 0.0
                    data["dof"] = 0

                # Calculate RMS in microseconds - simple and elegant
                if len(data["res"]) > 0:
                    import numpy as np

                    # Calculate RMS directly in seconds, then convert to microseconds
                    rms_s = np.sqrt(np.mean(data["res"] ** 2))
                    data["rms_us"] = rms_s.to(u.us)  # Convert to microseconds
                else:
                    data["rms_us"] = 0.0 * u.us  # Default with units

            except Exception as e:
                # Fallback if something goes wrong
                import logging

                logger = logging.getLogger(__name__)
                logger.error(f"Error in get_residuals_data: {e}", exc_info=True)
                data = {
                    "mjd": [],
                    "err": [],
                    "res": [],
                    "n": 0,
                    "chi2": 0.0,
                    "dof": 0,
                    "rms_us": 0.0 * u.us,
                }
        else:
            # No SPNTA available
            data = {
                "mjd": [],
                "err": [],
                "res": [],
                "n": 0,
                "chi2": 0.0,
                "dof": 0,
                "rms_us": 0.0 * u.us,
            }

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
            # Use Vela.jl's time_residuals method directly
            res_values = self._spnta.time_residuals(self._spnta.maxpost_params)

            # Convert to proper units
            res_quantity = res_values * u.s

            # Get MJD values from TOAs (these are PEPOCH-subtracted)
            mjd_values_relative = self._spnta.mjds  # numpy array, no units

            # Get PEPOCH from PINT model (preserves units)
            pepoch_quantity = self._spnta.model_pint["PEPOCH"].quantity  # astropy.time.Time

            # Convert PEPOCH to days (defensive unit handling)
            pepoch_days = float(pepoch_quantity.value)  # Extract value in days

            # Add PEPOCH offset to get absolute MJDs (defensive arithmetic)
            mjd_values_absolute = mjd_values_relative + pepoch_days

            # Convert to Astropy Quantity with proper units
            mjd_quantity = mjd_values_absolute * u.d

            # Get error values
            err_values = self._spnta.scaled_toa_unceritainties(self._spnta.maxpost_params)

            return {
                "mjd": mjd_quantity,  # Absolute MJDs in days
                "res": res_quantity,  # Residuals in seconds
                "err": err_values * u.s,  # Errors in seconds
            }
        except Exception as e:
            raise PulsarBackendError(
                f"Failed to compute residuals: {e}",
                suggestion="Check that Vela.jl is properly installed and model is valid",
                backend="Vela.jl",
            )

    def _compute_residuals(self) -> Any:
        """Compute residuals using Vela.jl"""
        # Use the correct SPNTA API
        return self._spnta.time_residuals(self._spnta.maxpost_params)
