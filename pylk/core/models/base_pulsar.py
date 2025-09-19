"""
Base pulsar class providing thin abstraction over pulsar backend objects.

This module provides the abstract base class for all pulsar backends,
following a thin interface design that exposes backend objects directly
for IPython widget integration and real-time updates.
"""

from abc import ABC, abstractmethod
from io import StringIO
from pathlib import Path
from typing import Any, Dict, List, Union

from .exceptions import PulsarParameterError
from .fitter_base import BaseFitter


class BasePulsar(ABC):
    """
    Thin abstraction over pulsar backend objects.

    This abstract base class provides a minimal interface that exposes
    backend objects directly, enabling IPython widget integration and
    real-time model updates while maintaining backend independence.
    """

    def __init__(
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO],
        **kwargs,
    ):
        """Initialize base pulsar with clear, unambiguous input types:
        - str: file path
        - Path: file path
        - StringIO: content
        """
        self._status_manager = kwargs.get("status_manager", None)
        self._backend_name = kwargs.get("backend_name", "Unknown")
        self._backend_type = kwargs.get("backend_type", "Unknown Backend")

        # Load data using simplified interface
        self.load_data(par_file, tim_file, **kwargs)

    @abstractmethod
    def load_data(
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO],
        **kwargs,
    ) -> None:
        """Load from any input type using duck typing:
        - str/Path: file path
        - StringIO: content
        """
        pass

    def _update_backend_status(self):
        """Update status bar with backend information - implemented in base class"""
        if self._status_manager:
            self._status_manager.update_backend_status(self._backend_name, self._backend_type)

    def _validate_parameter_exists(self, param_name: str) -> None:
        """
        Validate parameter exists in model.

        Args:
            param_name: Name of the parameter to validate

        Raises:
            PulsarParameterError: If parameter doesn't exist in model
        """
        if not hasattr(self.model, param_name):
            raise PulsarParameterError(
                f"Parameter '{param_name}' not found in model",
                param_name=param_name,
                backend=self._backend_name,
            )

    def _validate_parameter_value(self, param_name: str, value: Any) -> None:
        """
        Validate parameter value type and constraints.

        Args:
            param_name: Name of the parameter
            value: Value to validate

        Raises:
            PulsarParameterError: If value is invalid
        """
        if not isinstance(value, (int, float)) and not hasattr(value, "unit"):
            raise PulsarParameterError(
                f"Parameter value must be numeric or Astropy Quantity, got {type(value)}",
                param_name=param_name,
                value=value,
                backend=self._backend_name,
            )

    def _validate_parameter_batch(self, params: Dict[str, Any]) -> None:
        """
        Validate batch parameter operations.

        Args:
            params: Dictionary of parameter names to values

        Raises:
            PulsarParameterError: If any parameter is invalid
        """
        # Validate all parameters exist
        invalid_params = [name for name in params.keys() if not hasattr(self.model, name)]
        if invalid_params:
            raise PulsarParameterError(
                f"Parameters not found in model: {invalid_params}", backend=self._backend_name
            )

        # Validate all values
        for param_name, value in params.items():
            self._validate_parameter_value(param_name, value)

    @property
    @abstractmethod
    def model(self) -> Any:
        """Direct access to timing model object (e.g., PINT TimingModel)"""
        pass

    @model.setter
    @abstractmethod
    def model(self, value: Any) -> None:
        """Set timing model object"""
        pass

    @property
    @abstractmethod
    def toas(self) -> Any:
        """Direct access to TOAs object (e.g., PINT TOAs)"""
        pass

    @toas.setter
    @abstractmethod
    def toas(self, value: Any) -> None:
        """Set TOAs object"""
        pass

    @property
    @abstractmethod
    def fitter(self) -> Any:
        """Direct access to fitter object (e.g., PINT Fitter)"""
        pass

    @fitter.setter
    @abstractmethod
    def fitter(self, value: Any) -> None:
        """Set fitter object"""
        pass

    @property
    @abstractmethod
    def residuals(self) -> Any:
        """Direct access to residuals object (e.g., PINT Residuals)"""
        pass

    @residuals.setter
    @abstractmethod
    def residuals(self, value: Any) -> None:
        """Set residuals object"""
        pass

    @abstractmethod
    def create_fitter(self, fitter_type: str = "auto", **kwargs) -> BaseFitter:
        """
        Create appropriate fitter for this backend.

        Args:
            fitter_type: Type of fitter to create ("auto" for automatic selection)
            **kwargs: Additional fitter-specific parameters

        Returns:
            BaseFitter: Standardized fitter object appropriate for this backend
        """
        pass

    def fit(self, params: List[str] = None, **kwargs) -> Dict[str, Any]:
        """
        Convenience method to fit model parameters.

        Args:
            params: List of parameters to fit (None for all free parameters)
            **kwargs: Additional fitting parameters

        Returns:
            Dictionary with fitting results
        """
        fitter = self.create_fitter(**kwargs)
        if params is not None:
            # Set free parameters if specified
            if hasattr(fitter, "model") and hasattr(fitter.model, "free_params"):
                fitter.model.free_params = params

        # Perform the fit
        if hasattr(fitter, "fit_toas"):
            fitter.fit_toas()
        elif hasattr(fitter, "fit"):
            fitter.fit()
        else:
            raise NotImplementedError("Fitter does not support fitting")

        # Update the main model with fitted parameters
        if hasattr(fitter, "model") and hasattr(self, "model"):
            # Copy fitted parameters back to main model
            for param_name in self.model.params:
                if hasattr(fitter.model, param_name):
                    fitted_param = getattr(fitter.model, param_name)
                    main_param = getattr(self.model, param_name)
                    # Update the parameter value using the quantity directly
                    if hasattr(fitted_param, "quantity") and hasattr(main_param, "quantity"):
                        main_param.quantity = fitted_param.quantity
                    # Update the parameter uncertainty if available
                    if hasattr(fitted_param, "uncertainty") and hasattr(main_param, "uncertainty"):
                        main_param.uncertainty = fitted_param.uncertainty

        return {
            "success": True,
            "statistics": {
                "chi2": getattr(fitter.resids, "chi2", None) if hasattr(fitter, "resids") else None,
                "reduced_chi2": (
                    getattr(fitter.resids, "reduced_chi2", None)
                    if hasattr(fitter, "resids")
                    else None
                ),
                "dof": getattr(fitter.resids, "dof", None) if hasattr(fitter, "resids") else None,
                "rms": getattr(fitter.resids, "rms", None) if hasattr(fitter, "resids") else None,
            },
            "parameters": self.get_parameter_values(),
        }

    def get_parameter_value(self, param_name: str) -> Any:
        """
        Get parameter value from the model.

        Args:
            param_name: Name of the parameter

        Returns:
            Parameter value
        """
        self._validate_parameter_exists(param_name)
        param = getattr(self.model, param_name)
        # Return the full parameter object to preserve units
        return param

    def set_parameter_value(self, param_name: str, value: Any) -> None:
        """
        Set parameter value in the model.

        Args:
            param_name: Name of the parameter
            value: New value for the parameter
        """
        self._validate_parameter_exists(param_name)
        self._validate_parameter_value(param_name, value)

        param = getattr(self.model, param_name)
        if hasattr(param, "value"):
            # Set the value while preserving units
            if hasattr(value, "unit"):
                # If value has units, use it directly
                param.value = value
            else:
                # If value is plain number, assume it's in the same units
                param.value = value
        else:
            setattr(self.model, param_name, value)

    def get_free_parameters(self) -> Dict[str, Any]:
        """
        Get dictionary of free parameters with their values.

        Returns:
            Dictionary mapping parameter names to their values
        """
        if hasattr(self.model, "free_params"):
            params = {}
            for param_name in self.model.free_params:
                if hasattr(self.model, param_name):
                    param = getattr(self.model, param_name)
                    # Return the full parameter object to preserve units
                    params[param_name] = param
            return params
        return {}

    def set_free_parameters(self, params: Dict[str, Any]) -> None:
        """
        Set free parameters in the model.

        Args:
            params: Dictionary mapping parameter names to their values
        """
        # Use batch validation for better error reporting
        self._validate_parameter_batch(params)

        # Set all parameters
        for param_name, value in params.items():
            param = getattr(self.model, param_name)
            if hasattr(param, "value"):
                # Set the value while preserving units
                if hasattr(value, "unit"):
                    # If value has units, use it directly
                    param.value = value
                else:
                    # If value is plain number, assume it's in the same units
                    param.value = value
            else:
                setattr(self.model, param_name, value)

    def get_residuals_data(self) -> Dict[str, Any]:
        """
        Get residuals data for plotting and analysis.

        Returns:
            Dictionary with residuals data in format expected by PulsarModel
            All arrays are returned as Astropy quantities with units preserved
        """
        if not hasattr(self, "residuals") or self.residuals is None:
            return {}

        resids = self.residuals
        data = {}

        # Get TOA data - preserve units
        if hasattr(self, "toas") and self.toas is not None:
            mjds = self.toas.get_mjds()
            errors = self.toas.get_errors()

            # Always return as Astropy quantities with units
            data["mjd"] = mjds  # Keep as Quantity with units
            data["err"] = errors  # Keep as Quantity with units
            data["n"] = len(mjds)

        # Get residuals data - backends should provide consistent units
        if hasattr(resids, "time_resids"):
            res_values = resids.time_resids
            # Backends should provide consistent units - no conversion here
            data["res"] = res_values

        # Statistical measures
        if hasattr(resids, "chi2"):
            data["chi2"] = resids.chi2
        if hasattr(resids, "reduced_chi2"):
            data["reduced_chi2"] = resids.reduced_chi2
        if hasattr(resids, "dof"):
            data["dof"] = resids.dof

        # Calculate RMS in microseconds - backends should provide consistent units
        if "res" in data:
            import numpy as np

            res_quantity = data["res"]

            # Backends should provide residuals in microseconds
            if hasattr(res_quantity, "value"):
                # Astropy Quantity - calculate RMS with units preserved
                rms_quantity = np.sqrt(np.mean(res_quantity**2))
                data["rms_us"] = rms_quantity  # Keep as Quantity with units
            else:
                # Convert to numpy array if it's a list
                res_array = np.array(res_quantity)
                data["rms_us"] = float(np.sqrt(np.mean(res_array**2)))
        else:
            data["rms_us"] = 0.0

        return data

    def get_parameter_values(self) -> Dict[str, Any]:
        """Get all parameter values with units preserved.

        Returns:
            Dictionary mapping parameter names to their values with units
        """
        params = {}
        if hasattr(self.model, "params"):
            for param_name in self.model.params:
                params[param_name] = self.get_parameter_value(param_name)
        return params

    def update_parameter_states(self, selected_parameters: List[str]) -> None:
        """Update parameter states (frozen/unfrozen).

        Args:
            selected_parameters: List of parameters to unfreeze (others will be frozen)
        """
        if hasattr(self.model, "free_params"):
            self.model.free_params = selected_parameters

    def compute_residuals(self) -> Dict[str, Any]:
        """Compute residuals with units preserved.

        Returns:
            Dictionary containing residuals with units
        """
        # This is a placeholder - subclasses should implement this
        # For now, return empty residuals
        return {"mjd": [], "res": [], "err": []}
