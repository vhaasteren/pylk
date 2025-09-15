"""
PINT pulsar implementation providing thin wrapper around PINT objects.

This module provides the PintPulsar class that wraps PINT's TimingModel,
TOAs, and Fitter objects with a thin interface for direct object access.
"""

from io import StringIO
from pathlib import Path
from typing import Any, Dict, List, Union

from .base_pulsar import BasePulsar


class PintPulsar(BasePulsar):
    """
    Thin wrapper around PINT TimingModel + TOAs + Fitter.

    This class provides direct access to PINT objects while following
    PINT's natural workflow patterns and including robust error handling
    for optional PINT features.
    """

    def __init__(
        self,
        par_content: str = None,
        tim_content: str = None,
        par_path: Union[str, Path] = None,
        tim_path: Union[str, Path] = None,
        par_file: Union[str, Path, StringIO] = None,
        tim_file: Union[str, Path, StringIO] = None,
    ):
        """
        Initialize with string content, file paths, or file-like objects.

        Args:
            par_content: PAR file content as string
            tim_content: TIM file content as string
            par_path: Path to PAR file
            tim_path: Path to TIM file
            par_file: PAR file content (string, path, or StringIO)
            tim_file: TIM file content (string, path, or StringIO)
        """
        self._model = None
        self._toas = None
        self._fitter = None

        if par_content and tim_content:
            self.load_from_strings(par_content, tim_content)
        elif par_path and tim_path:
            self.load_from_files(par_path, tim_path)
        elif par_file and tim_file:
            self.load_from_file_like(par_file, tim_file)
        else:
            raise ValueError(
                "Must provide either content strings, file paths, or file-like objects"
            )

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
            return self._fitter.resids
        else:
            # Create residuals without fitter if needed
            from pint.residuals import Residuals

            return Residuals(self._toas, self._model)

    @residuals.setter
    def residuals(self, value: Any) -> None:
        """Set PINT Residuals object"""
        if self._fitter is not None:
            self._fitter.resids = value

    def load_from_strings(self, par_content: str, tim_content: str) -> None:
        """Load model and TOAs from string content (PINT pattern)"""
        from io import StringIO

        from pint.models import get_model_and_toas

        par_io = StringIO(par_content)
        tim_io = StringIO(tim_content)
        self._model, self._toas = get_model_and_toas(par_io, tim_io)
        self._process_toas()  # Apply PINT's TOA processing pipeline
        self._fitter = None  # Create on demand

    def load_from_files(self, par_path: Union[str, Path], tim_path: Union[str, Path]) -> None:
        """Load model and TOAs from files (PINT pattern)"""
        from pint.models import get_model_and_toas

        self._model, self._toas = get_model_and_toas(par_path, tim_path)
        self._process_toas()  # Apply PINT's TOA processing pipeline
        self._fitter = None  # Create on demand

    def load_from_file_like(
        self, par_file: Union[str, Path, StringIO], tim_file: Union[str, Path, StringIO]
    ) -> None:
        """Load model and TOAs from file-like objects (PINT pattern)"""
        from pint.models import get_model_and_toas

        self._model, self._toas = get_model_and_toas(par_file, tim_file)
        self._process_toas()  # Apply PINT's TOA processing pipeline
        self._fitter = None  # Create on demand

    def create_fitter(self, fitter_type: str = "auto", downhill: bool = True, **kwargs) -> Any:
        """Create PINT fitter (follows PINT patterns)"""
        from pint.fitter import Fitter
        import pint.fitter as fitter_module

        if fitter_type == "auto":
            self._fitter = Fitter.auto(self._toas, self._model, downhill=downhill, **kwargs)
        else:
            # Create specific fitter type - get from module, not Fitter class
            fitter_class = getattr(fitter_module, fitter_type, None)
            if fitter_class is None:
                raise ValueError(f"Unknown fitter type: {fitter_type}")
            self._fitter = fitter_class(self._toas, self._model, **kwargs)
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
            return getattr(self._model, param_name).value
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
                # Handle units properly - convert to dimensionless for info
                if hasattr(freqs, "value"):
                    # Astropy Quantity - extract value
                    info["freq_min"] = float(freqs.min().value)
                    info["freq_max"] = float(freqs.max().value)
                    info["freq_mean"] = float(freqs.mean().value)
                    info["freq_std"] = float(freqs.std().value)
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
                "mjd": residuals.get_MJDs(),
                "res": residuals.resids,
                "err": residuals.get_data_error()
            }
        except ImportError:
            # Fallback if PINT not available
            return {"mjd": [], "res": [], "err": []}
