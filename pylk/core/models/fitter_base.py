"""
Base fitter interface for standardized fitting across all backends.

This module provides a common interface for all fitter implementations,
ensuring consistency in how fitters are used across different backends.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseFitter(ABC):
    """
    Abstract base class for all fitter implementations.

    This class defines the standard interface that all fitters must implement,
    ensuring consistency across different backends (PINT, Vela.jl, Mock).
    """

    def __init__(self, model: Any, toas: Any, **kwargs):
        """
        Initialize fitter with model and TOAs.

        Args:
            model: Timing model object
            toas: TOAs object
            **kwargs: Backend-specific fitter parameters
        """
        self.model = model
        self.toas = toas
        self.result = None
        self._resids = None

    @abstractmethod
    def fit(self) -> Dict[str, Any]:
        """
        Run the fitting optimization.

        Returns:
            Dictionary containing fit results with standardized keys:
            - success: bool - Whether the fit was successful
            - message: str - Status message
            - fun: float - Final objective function value (e.g., chi2)
            - nfev: int - Number of function evaluations
            - nit: int - Number of iterations
            - parameters: Dict[str, Any] - Fitted parameter values
            - statistics: Dict[str, Any] - Fit statistics (chi2, dof, etc.)
        """
        pass

    @property
    def residuals(self) -> Optional[Any]:
        """
        Get residuals from the last fit.

        Returns:
            Residuals object or None if no fit has been performed
        """
        return self._resids

    @property
    def is_fitted(self) -> bool:
        """
        Check if fitter has been run successfully.

        Returns:
            True if fitter has been run and was successful
        """
        return self.result is not None and self.result.get("success", False)

    def get_fit_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the fit results.

        Returns:
            Dictionary with fit summary information
        """
        if not self.is_fitted:
            return {"status": "not_fitted", "message": "No successful fit performed"}

        return {
            "status": "fitted" if self.result.get("success", False) else "failed",
            "message": self.result.get("message", "Unknown status"),
            "objective_value": self.result.get("fun"),
            "iterations": self.result.get("nit"),
            "function_evaluations": self.result.get("nfev"),
            "parameters": self.result.get("parameters", {}),
            "statistics": self.result.get("statistics", {}),
        }
