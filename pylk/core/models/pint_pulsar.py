"""
PINT pulsar implementation providing thin wrapper around PINT objects.

This module provides the PintPulsar class that wraps PINT's TimingModel,
TOAs, and Fitter objects with a thin interface for direct object access.
"""

from io import StringIO
from pathlib import Path
from typing import Any, Dict, List, Union

from .base_pulsar import BasePulsar
from .fitter_base import BaseFitter


class PintFitterWrapper(BaseFitter):
    """Standardized wrapper for PINT fitters"""

    def __init__(self, pint_fitter, model, toas):
        super().__init__(model, toas)
        self._pint_fitter = pint_fitter

    def fit(self) -> Dict[str, Any]:
        """Run PINT fitting with standardized return format"""
        try:
            # Run the PINT fit
            self._pint_fitter.fit_toas()

            # Get fit results
            result = self._pint_fitter.resids

            # Return standardized result format
            self.result = {
                "success": True,
                "message": "Fit completed successfully",
                "fun": getattr(result, "chi2", None),
                "nfev": getattr(self._pint_fitter, "nfev", None),
                "nit": getattr(self._pint_fitter, "nit", None),
                "parameters": self._get_parameter_values(),
                "statistics": self._get_fit_statistics(),
            }

            # Store residuals
            self._resids = result

            return self.result

        except Exception as e:
            self.result = {
                "success": False,
                "message": f"Fit failed: {e}",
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
            for param_name in self.model.params:
                param = getattr(self.model, param_name)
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
            if hasattr(self._pint_fitter, "resids") and self._pint_fitter.resids is not None:
                resids = self._pint_fitter.resids
                return {
                    "chi2": getattr(resids, "chi2", None),
                    "dof": getattr(resids, "dof", None),
                    "reduced_chi2": getattr(resids, "reduced_chi2", None),
                }
            return {"chi2": None, "dof": None, "reduced_chi2": None}
        except Exception:
            return {"chi2": None, "dof": None, "reduced_chi2": None}


class PintPulsar(BasePulsar):
    """
    PINT backend implementation following BasePulsar interface.

    This class provides a Python-based pulsar timing backend using the PINT
    (PINT Is Not Tempo) package. It implements all BasePulsar abstract methods
    with direct access to PINT objects and robust error handling for optional
    PINT features.

    Key Features:
    - Direct access to PINT TimingModel, TOAs, and Fitter objects
    - Robust error handling for optional PINT features
    - Full units preservation throughout all operations
    - Support for both narrowband and wideband timing
    - Duck typing support for file inputs (str/Path/StringIO)

    Example:
        >>> from pylk.core.models.pint_pulsar import PintPulsar
        >>> pulsar = PintPulsar("pulsar.par", "pulsar.tim")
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
        """Initialize with PINT backend"""
        # Set backend information for status display
        kwargs["backend_name"] = "PINT"
        kwargs["backend_type"] = "Python Pulsar Timing Package"

        self._model = None
        self._toas = None
        self._fitter = None

        # Call parent constructor which handles status manager and load_data
        super().__init__(par_file, tim_file, **kwargs)

    @property
    def model(self) -> Any:
        """Direct access to PINT TimingModel object"""
        return self._model

    @model.setter
    def model(self, value: Any) -> None:
        """Set PINT TimingModel object"""
        self._model = value

    @property
    def toas(self) -> Any:
        """Direct access to PINT TOAs object"""
        return self._toas

    @toas.setter
    def toas(self, value: Any) -> None:
        """Set PINT TOAs object"""
        self._toas = value

    @property
    def fitter(self) -> Any:
        """Direct access to PINT Fitter object"""
        return self._fitter

    @fitter.setter
    def fitter(self, value: Any) -> None:
        """Set PINT Fitter object"""
        self._fitter = value

    @property
    def residuals(self) -> Any:
        """Direct access to PINT Residuals object"""
        if self._fitter is not None:
            if hasattr(self._fitter, "resids"):
                return self._fitter.resids
            elif hasattr(self._fitter, "_resids"):
                return self._fitter._resids
            else:
                return None
        else:
            # Create residuals without fitter if needed
            from pint.residuals import Residuals

            return Residuals(self._toas, self._model)

    @residuals.setter
    def residuals(self, value: Any) -> None:
        """Set PINT Residuals object"""
        if self._fitter is not None:
            self._fitter.resids = value

    def load_data(
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO],
        **kwargs,
    ) -> None:
        """Load data using duck typing:
        - str/Path: file path
        - StringIO: content
        """
        from io import StringIO

        from pint.models import get_model_and_toas

        # Use duck typing to determine input type
        if isinstance(par_file, StringIO) or hasattr(par_file, "read"):
            # StringIO or file-like object - treat as content
            if hasattr(par_file, "read"):
                par_content = par_file.read()
            else:
                par_content = par_file.getvalue()
            if hasattr(tim_file, "read"):
                tim_content = tim_file.read()
            else:
                tim_content = tim_file.getvalue()

            par_io = StringIO(par_content)
            tim_io = StringIO(tim_content)
            self._model, self._toas = get_model_and_toas(par_io, tim_io)
        else:
            # str or Path - treat as file path
            self._model, self._toas = get_model_and_toas(par_file, tim_file)

        self._process_toas()
        self._fitter = None

        # Update status bar after successful loading (inherited from BasePulsar)
        self._update_backend_status()

    def create_fitter(
        self, fitter_type: str = "auto", downhill: bool = True, **kwargs
    ) -> BaseFitter:
        """Create standardized PINT fitter"""
        import pint.fitter as fitter_module
        from pint.fitter import Fitter

        if fitter_type == "auto":
            pint_fitter = Fitter.auto(self._toas, self._model, downhill=downhill, **kwargs)
        else:
            # Create specific fitter type - get from module, not Fitter class
            fitter_class = getattr(fitter_module, fitter_type, None)
            if fitter_class is None:
                raise ValueError(f"Unknown fitter type: {fitter_type}")
            pint_fitter = fitter_class(self._toas, self._model, **kwargs)

        # Wrap in standardized interface
        self._fitter = PintFitterWrapper(pint_fitter, self._model, self._toas)
        return self._fitter

    def _process_toas(self) -> None:
        """Apply PINT's standard TOA processing pipeline"""
        if self._toas is None:
            return

        # Apply clock corrections
        self._toas.apply_clock_corrections(include_bipm=False)

        # Compute TDBs
        self._toas.compute_TDBs()

        # Handle optional planet Shapiro delays
        try:
            planet_ephems = self._model.PLANET_SHAPIRO.value
        except AttributeError:
            planet_ephems = False

        # Compute positions and velocities
        self._toas.compute_posvels(planets=planet_ephems)

    def _get_optional_parameter(self, param_name: str, default_value: Any) -> Any:
        """Safely get optional PINT parameters"""
        try:
            return getattr(self._model, param_name)  # Return full parameter object
        except AttributeError:
            return default_value

    def get_ephemeris_info(self) -> Dict[str, Any]:
        """Get ephemeris information from TOAs"""
        if self._toas is None:
            return {}

        info = {}

        # Ephemeris
        if hasattr(self._toas, "ephem"):
            info["ephem"] = self._toas.ephem

        # Clock correction info
        if hasattr(self._toas, "clock_corr_info"):
            info["clock_corr_info"] = self._toas.clock_corr_info

        # Planets
        if hasattr(self._toas, "planets"):
            info["planets"] = self._toas.planets

        return info

    def get_observatory_info(self) -> Dict[str, Any]:
        """Get observatory information from TOAs"""
        if self._toas is None:
            return {}

        info = {}

        # Observatory codes
        if hasattr(self._toas, "observatories"):
            info["observatories"] = list(self._toas.observatories)

        # Number of TOAs per observatory
        if hasattr(self._toas, "table") and "obs" in self._toas.table.colnames:
            from collections import Counter

            obs_counts = Counter(self._toas.table["obs"])
            info["toa_counts"] = dict(obs_counts)

        return info

    def get_frequency_info(self) -> Dict[str, Any]:
        """Get frequency information from TOAs"""
        if self._toas is None:
            return {}

        info = {}

        # Frequency range
        if hasattr(self._toas, "freqs"):
            freqs = self._toas.freqs
            if len(freqs) > 0:
                # Handle units properly - preserve units in info
                if hasattr(freqs, "value"):
                    # Astropy Quantity - keep as quantities
                    info["freq_min"] = freqs.min()
                    info["freq_max"] = freqs.max()
                    info["freq_mean"] = freqs.mean()
                    info["freq_std"] = freqs.std()
                else:
                    # Plain array
                    info["freq_min"] = float(freqs.min())
                    info["freq_max"] = float(freqs.max())
                    info["freq_mean"] = float(freqs.mean())
                    info["freq_std"] = float(freqs.std())

        # Wideband data
        if hasattr(self._toas, "is_wideband"):
            info["is_wideband"] = self._toas.is_wideband()

        return info

    def get_timing_info(self) -> Dict[str, Any]:
        """Get timing information from TOAs"""
        if self._toas is None:
            return {}

        info = {}

        # Time range
        if hasattr(self._toas, "get_mjds"):
            mjds = self._toas.get_mjds()
            if len(mjds) > 0:
                # Handle units properly - convert to dimensionless for info
                if hasattr(mjds, "value"):
                    # Astropy Quantity - extract value
                    info["mjd_min"] = float(mjds.min().value)
                    info["mjd_max"] = float(mjds.max().value)
                    info["mjd_span"] = float(mjds.max().value - mjds.min().value)
                else:
                    # Plain array
                    info["mjd_min"] = float(mjds.min())
                    info["mjd_max"] = float(mjds.max())
                    info["mjd_span"] = float(mjds.max() - mjds.min())

        # Number of TOAs
        if hasattr(self._toas, "ntoas"):
            info["ntoas"] = self._toas.ntoas

        return info

    def get_parameter_values(self) -> Dict[str, Any]:
        """Get all parameter values with units preserved."""
        params = {}
        if hasattr(self._model, "params"):
            for param_name in self._model.params:
                params[param_name] = self.get_parameter_value(param_name)
        return params

    def update_parameter_states(self, selected_parameters: List[str]) -> None:
        """Update parameter states (frozen/unfrozen)."""
        if hasattr(self._model, "free_params"):
            self._model.free_params = selected_parameters

    def compute_residuals(self) -> Dict[str, Any]:
        """Compute residuals with units preserved."""
        if not self._model or not self._toas:
            return {"mjd": [], "res": [], "err": []}

        try:
            from pint.residuals import Residuals

            residuals = Residuals(self._toas, self._model)

            return {
                "mjd": residuals.toas.get_mjds(),
                "res": residuals.resids,
                "err": residuals.get_data_error(),
            }
        except ImportError:
            # Fallback if PINT not available
            return {"mjd": [], "res": [], "err": []}
