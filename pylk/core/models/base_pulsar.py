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


class BasePulsar(ABC):
    """
    Thin abstraction over pulsar backend objects.

    This abstract base class provides a minimal interface that exposes
    backend objects directly, enabling IPython widget integration and
    real-time model updates while maintaining backend independence.
    """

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
    def create_fitter(self, fitter_type: str = "auto", **kwargs) -> Any:
        """
        Create appropriate fitter for this backend.

        Args:
            fitter_type: Type of fitter to create ("auto" for automatic selection)
            **kwargs: Additional fitter-specific parameters

        Returns:
            Fitter object appropriate for this backend
        """
        pass

    @abstractmethod
    def load_from_strings(self, par_content: str, tim_content: str) -> None:
        """
        Load from string content (for testing).

        Args:
            par_content: PAR file content as string
            tim_content: TIM file content as string
        """
        pass

    @abstractmethod
    def load_from_files(self, par_path: Union[str, Path], tim_path: Union[str, Path]) -> None:
        """
        Load from files (for production).

        Args:
            par_path: Path to PAR file
            tim_path: Path to TIM file
        """
        pass

    @abstractmethod
    def load_from_file_like(
        self, par_file: Union[str, Path, StringIO], tim_file: Union[str, Path, StringIO]
    ) -> None:
        """
        Load from file-like objects (strings, paths, or StringIO).

        Args:
            par_file: PAR file content (string, path, or StringIO)
            tim_file: TIM file content (string, path, or StringIO)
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
        if hasattr(self.model, param_name):
            param = getattr(self.model, param_name)
            if hasattr(param, "value"):
                return param.value
            return param
        raise AttributeError(f"Parameter '{param_name}' not found in model")

    def set_parameter_value(self, param_name: str, value: Any) -> None:
        """
        Set parameter value in the model.

        Args:
            param_name: Name of the parameter
            value: New value for the parameter
        """
        if hasattr(self.model, param_name):
            param = getattr(self.model, param_name)
            if hasattr(param, "value"):
                param.value = value
            else:
                setattr(self.model, param_name, value)
        else:
            raise AttributeError(f"Parameter '{param_name}' not found in model")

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
                    if hasattr(param, "value"):
                        params[param_name] = param.value
                    else:
                        params[param_name] = param
            return params
        return {}

    def set_free_parameters(self, params: Dict[str, Any]) -> None:
        """
        Set free parameters in the model.

        Args:
            params: Dictionary mapping parameter names to their values
        """
        for param_name, value in params.items():
            self.set_parameter_value(param_name, value)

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
                # Astropy Quantity - extract value for calculation
                data["rms_us"] = float(np.sqrt(np.mean(res_quantity.value**2)))
            else:
                # Plain array - use directly
                data["rms_us"] = float(np.sqrt(np.mean(res_quantity**2)))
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
