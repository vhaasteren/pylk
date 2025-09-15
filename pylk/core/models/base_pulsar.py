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

    @property
    @abstractmethod
    def toas(self) -> Any:
        """Direct access to TOAs object (e.g., PINT TOAs)"""
        pass

    @property
    @abstractmethod
    def fitter(self) -> Any:
        """Direct access to fitter object (e.g., PINT Fitter)"""
        pass

    @property
    @abstractmethod
    def residuals(self) -> Any:
        """Direct access to residuals object (e.g., PINT Residuals)"""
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

        return {
            "chi2": getattr(fitter.resids, "chi2", None) if hasattr(fitter, "resids") else None,
            "reduced_chi2": (
                getattr(fitter.resids, "reduced_chi2", None) if hasattr(fitter, "resids") else None
            ),
            "dof": getattr(fitter.resids, "dof", None) if hasattr(fitter, "resids") else None,
            "fitter": fitter,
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

    def get_free_parameters(self) -> List[str]:
        """
        Get list of free parameters in the model.

        Returns:
            List of free parameter names
        """
        if hasattr(self.model, "free_params"):
            return list(self.model.free_params)
        return []

    def set_free_parameters(self, params: List[str]) -> None:
        """
        Set free parameters in the model.

        Args:
            params: List of parameter names to set as free
        """
        if hasattr(self.model, "free_params"):
            self.model.free_params = params
        else:
            raise AttributeError("Model does not support free_params")

    def get_residuals_data(self) -> Dict[str, Any]:
        """
        Get residuals data for plotting and analysis.

        Returns:
            Dictionary with residuals data
        """
        if not hasattr(self, "residuals") or self.residuals is None:
            return {}

        resids = self.residuals
        data = {}

        # Time residuals
        if hasattr(resids, "time_resids"):
            data["time_resids"] = resids.time_resids
        if hasattr(resids, "phase_resids"):
            data["phase_resids"] = resids.phase_resids

        # Statistical measures
        if hasattr(resids, "chi2"):
            data["chi2"] = resids.chi2
        if hasattr(resids, "reduced_chi2"):
            data["reduced_chi2"] = resids.reduced_chi2
        if hasattr(resids, "dof"):
            data["dof"] = resids.dof

        # TOA information
        if hasattr(self, "toas") and self.toas is not None:
            if hasattr(self.toas, "get_mjds"):
                data["mjds"] = self.toas.get_mjds()
            if hasattr(self.toas, "get_errors"):
                data["errors"] = self.toas.get_errors()

        return data
