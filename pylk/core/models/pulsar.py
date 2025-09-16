"""Core pulsar data model using PINT (GUI-agnostic)."""

from __future__ import annotations

import hashlib
from io import StringIO
from pathlib import Path
from typing import Any

import numpy as np
from PyQt6.QtCore import QObject, pyqtSignal

from ..logging_config import get_logger
from .base_pulsar import BasePulsar
from .mock_pulsar import MockPulsar
from .pint_pulsar import PintPulsar

logger = get_logger(__name__)

# Try to import PINT, handle gracefully if not available
try:
    import pint  # type: ignore[import-untyped]
    from pint.models import get_model_and_toas  # type: ignore[import-untyped]
    from pint.residuals import Residuals  # type: ignore[import-untyped]

    PINT_AVAILABLE = True
except ImportError:
    PINT_AVAILABLE = False

    # Create dummy classes for type hints
    class _DummyPint:
        class models:
            @staticmethod
            def get_model_and_toas(*args: Any, **kwargs: Any) -> tuple[Any, Any]:
                raise ImportError("PINT not available")

        class residuals:
            class Residuals:
                def __init__(self, *args: Any, **kwargs: Any) -> None:
                    raise ImportError("PINT not available")

    # Create module-like objects
    pint = _DummyPint()
    get_model_and_toas = pint.models.get_model_and_toas
    Residuals = pint.residuals.Residuals


class PulsarModel(QObject):
    """Core model for pulsar data loaded from PAR+TIM files (GUI-agnostic)."""

    # Class attribute for PINT availability
    PINT_AVAILABLE = PINT_AVAILABLE

    # Qt signals
    selectionChanged = pyqtSignal(np.ndarray)  # Boolean array of selected TOAs
    residualsChanged = pyqtSignal(dict)  # Residuals data
    modelChanged = pyqtSignal()  # Model parameters changed
    toasChanged = pyqtSignal()  # TOA data changed

    def __init__(self, parent: QObject | None = None, backend: str = "pint") -> None:
        """Initialize the pulsar model.

        Args:
            parent: Optional parent QObject
            backend: Backend type ("pint" or "mock")

        Raises:
            ValueError: If backend type is invalid
        """
        super().__init__(parent)

        # Validate backend type
        if backend not in ["pint", "mock"]:
            raise ValueError(f"Invalid backend type: {backend}. Must be 'pint' or 'mock'")

        self._backend_type = backend
        self._pulsar: BasePulsar | None = None
        self._par_path: str | None = None
        self._tim_path: str | None = None
        self._selected_mask: np.ndarray | None = None

        # Fitting state
        self._is_fitted = False
        self._prefit_model = None
        self._postfit_model = None
        self._fit_statistics = None

    @property
    def model(self) -> Any:
        """The loaded timing model."""
        return self._pulsar.model if self._pulsar else None

    @model.setter
    def model(self, value: Any) -> None:
        """Set the timing model."""
        if self._pulsar:
            self._pulsar.model = value

    @property
    def toas(self) -> Any:
        """The loaded TOAs."""
        return self._pulsar.toas if self._pulsar else None

    @toas.setter
    def toas(self, value: Any) -> None:
        """Set the TOAs."""
        if self._pulsar:
            self._pulsar.toas = value

    @property
    def residuals(self) -> Any:
        """The pre-fit residuals."""
        return self._pulsar.residuals if self._pulsar else None

    @residuals.setter
    def residuals(self, value: Any) -> None:
        """Set the residuals."""
        if self._pulsar:
            self._pulsar.residuals = value

    @property
    def par_path(self) -> str | None:
        """Path to the loaded PAR file."""
        return self._par_path

    @property
    def tim_path(self) -> str | None:
        """Path to the loaded TIM file."""
        return self._tim_path

    @property
    def backend_type(self) -> str:
        """The current backend type."""
        return self._backend_type

    @property
    def is_loaded(self) -> bool:
        """True if both PAR and TIM files are loaded."""
        return (
            self._pulsar is not None
            and self._pulsar.model is not None
            and self._pulsar.toas is not None
        )

    def get_data(self) -> Any:
        """Get the current data."""
        return {
            "model": self.model,
            "toas": self.toas,
            "residuals": self.residuals,
            "par_path": self._par_path,
            "tim_path": self._tim_path,
            "backend_type": self._backend_type,
        }

    # ===== Dynamic Parameter Filtering Methods =====

    def get_fittable_parameters(self) -> list[str]:
        """Get parameters that can be fitted based on PINT's own logic.

        Returns:
            List of parameter names that are fittable according to PINT
        """
        if not self._pulsar or not self._pulsar.model:
            return []

        model = self._pulsar.model
        return model.fittable_params

    def get_parameters_for_gui(self) -> list[str]:
        """Get parameters that should be shown in GUI based on PINT analysis.

        This method uses PINT's own parameter system to determine which parameters
        should be displayed in the GUI, filtering out:
        - Parameters in PINT's ignore_params list
        - Function parameters (derived/computed parameters)
        - Parameters without quantity values

        Note: This shows ALL fittable parameters regardless of frozen state,
        allowing users to control which parameters are fitted via checkboxes.

        Returns:
            List of parameter names suitable for GUI display
        """
        if not self._pulsar or not self._pulsar.model:
            return []

        model = self._pulsar.model
        gui_params = []

        # Get PINT's ignore parameters (module-level constant)
        try:
            from pint.models.timing_model import ignore_params
        except ImportError:
            # Fallback if PINT not available
            ignore_params = set()

        for param_name in model.params:
            param = getattr(model, param_name)

            # Skip if in PINT's ignore list
            if param_name in ignore_params:
                continue

            # Skip if function parameter (derived/computed)
            if hasattr(param, "paramType") and param.paramType == "funcParameter":
                continue

            # Skip if no quantity value
            if not hasattr(param, "quantity") or param.quantity is None:
                continue

            # Include if fittable according to PINT (regardless of frozen state)
            if param_name in model.fittable_params:
                gui_params.append(param_name)

        return gui_params

    def get_parameter_info(self, param_name: str) -> dict[str, Any]:
        """Get detailed information about a parameter for GUI display.

        Args:
            param_name: Name of the parameter to analyze

        Returns:
            Dictionary containing parameter metadata
        """
        if not self._pulsar or not self._pulsar.model:
            return {}

        model = self._pulsar.model

        try:
            param = getattr(model, param_name)
        except AttributeError:
            return {}

        # Get PINT's ignore parameters
        try:
            from pint.models.timing_model import ignore_params
        except ImportError:
            ignore_params = set()

        return {
            "name": param_name,
            "fittable": param_name in model.fittable_params,
            "frozen": getattr(param, "frozen", True),
            "has_quantity": hasattr(param, "quantity") and param.quantity is not None,
            "is_func_param": hasattr(param, "paramType") and param.paramType == "funcParameter",
            "is_mask_param": hasattr(param, "paramType") and param.paramType == "maskParameter",
            "in_ignore_list": param_name in ignore_params,
            "units": getattr(param, "units", ""),
            "value": getattr(param, "quantity", None),
            "uncertainty": getattr(param, "uncertainty", None),
            "description": getattr(param, "description", ""),
        }

    def get_parameter_groups(self) -> dict[str, list[str]]:
        """Get parameters grouped by component for GUI display.

        Returns:
            Dictionary mapping component names to lists of parameter names
        """
        if not self._pulsar or not self._pulsar.model:
            return {}

        model = self._pulsar.model
        gui_params = self.get_parameters_for_gui()
        groups = {}

        for comp_name, comp in model.components.items():
            comp_params = [p for p in gui_params if p in comp.params]
            if comp_params:
                groups[comp_name] = comp_params

        return groups

    def load(
        self,
        par_path: str | StringIO,
        tim_path: str | StringIO,
        fitter: str = "auto",
        ephem: str | None = None,
    ) -> None:
        """Load PAR and TIM files using the current backend.

        Args:
            par_path: Path to PAR file or StringIO object
            tim_path: Path to TIM file or StringIO object
            fitter: Fitter type (default: "auto")
            ephem: Ephemeris to use (default: None for PINT default)
        """
        try:
            # Handle StringIO objects by creating temporary files
            if hasattr(par_path, "read"):
                import tempfile

                par_content = par_path.read()
                par_path.seek(0)  # Reset StringIO position
                with tempfile.NamedTemporaryFile(mode="w", suffix=".par", delete=False) as f:
                    f.write(par_content)
                    par_path_str = f.name
            else:
                par_path_str = str(Path(par_path).resolve())

            if hasattr(tim_path, "read"):
                import tempfile

                tim_content = tim_path.read()
                tim_path.seek(0)  # Reset StringIO position
                with tempfile.NamedTemporaryFile(mode="w", suffix=".tim", delete=False) as f:
                    f.write(tim_content)
                    tim_path_str = f.name
            else:
                tim_path_str = str(Path(tim_path).resolve())

            logger.info(f"Loading PAR file: {par_path_str}")
            logger.info(f"Loading TIM file: {tim_path_str}")
            logger.info(f"Using backend: {self._backend_type}")

            # Create backend-specific pulsar
            if self._backend_type == "pint":
                self._pulsar = PintPulsar(par_path=par_path_str, tim_path=tim_path_str)
            elif self._backend_type == "mock":
                raise ValueError(
                    "Mock backend cannot load from files - use load_mock_data() instead"
                )
            else:
                raise ValueError(f"Unknown backend type: {self._backend_type}")

            self._par_path = par_path_str
            self._tim_path = tim_path_str

            logger.info(f"Successfully loaded model with {self._backend_type} backend")
            logger.info(f"Loaded {self._pulsar.toas.ntoas} TOAs")

            # Initialize selection mask
            self._selected_mask = np.zeros(self._pulsar.toas.ntoas, dtype=bool)
            logger.debug(f"Initialized selection mask for {self._pulsar.toas.ntoas} TOAs")

            # Emit Qt signals
            self.modelChanged.emit()
            self.toasChanged.emit()
            self.selectionChanged.emit(self._selected_mask)

            # Compute and emit residuals
            self.compute_prefit_residuals()

        except Exception as e:
            logger.error(f"Failed to load project: {e}", exc_info=True)
            self.clear()
            raise

    def load_mock_data(self, complexity: str = "simple", n_toas: int = 100) -> None:
        """Load mock pulsar data for testing purposes.

        Args:
            complexity: Complexity level ("simple", "medium", "complex")
            n_toas: Number of TOAs to generate
        """
        try:
            logger.info(f"Loading mock pulsar data: complexity={complexity}, n_toas={n_toas}")

            # Force mock backend for mock data
            self._backend_type = "mock"

            # Create mock pulsar
            self._pulsar = MockPulsar(complexity=complexity, n_toas=n_toas)

            # Set mock paths
            self._par_path = "MOCK_PAR"
            self._tim_path = "MOCK_TIM"

            logger.info(f"Successfully loaded mock model with {n_toas} TOAs")

            # Initialize selection mask
            self._selected_mask = np.zeros(self._pulsar.toas.ntoas, dtype=bool)
            logger.debug(f"Initialized selection mask for {self._pulsar.toas.ntoas} mock TOAs")

            # Reset fitting state
            self._is_fitted = False
            self._prefit_model = None
            self._postfit_model = None
            self._fit_statistics = None

            # Emit Qt signals
            self.modelChanged.emit()
            self.toasChanged.emit()
            self.selectionChanged.emit(self._selected_mask)

            # Compute and emit residuals
            self.compute_prefit_residuals()

        except Exception as e:
            logger.error(f"Failed to load mock data: {e}", exc_info=True)
            self.clear()
            raise

    def compute_prefit_residuals(self) -> dict[str, Any]:
        """Compute pre-fit residuals and emit residualsChanged signal.

        Returns:
            dict with keys: mjd, res, err, rms_us, n
        """
        if not self.is_loaded:
            logger.warning("No model or TOAs loaded")
            return {}

        try:
            # Use the backend's residuals computation
            residuals_data = self._pulsar.get_residuals_data()

            # Emit the residuals changed signal
            self.residualsChanged.emit(residuals_data)

            logger.info(
                f"Computed residuals: {residuals_data['n']} points, RMS = {residuals_data['rms_us']:.2f} μs"
            )

            return residuals_data

        except Exception as e:
            logger.error(f"Failed to compute residuals: {e}", exc_info=True)
            return {}

    def clear(self) -> None:
        """Clear loaded data."""
        self._pulsar = None
        self._par_path = None
        self._tim_path = None
        self._selected_mask = None

    def hash_model_params(self) -> str:
        """Compute hash of model parameters."""
        if not self._pulsar or not self._pulsar.model:
            return ""

        try:
            # Get model parameters as string and hash
            if hasattr(self._pulsar.model, "params"):
                model_str = str(self._pulsar.model.params)
            else:
                # Fallback to string representation of model
                model_str = str(self._pulsar.model)
            return hashlib.md5(model_str.encode()).hexdigest()[:8]
        except Exception:
            return ""

    def hash_toas(self) -> str:
        """Compute hash of TOAs."""
        if not self._pulsar or not self._pulsar.toas:
            return ""

        try:
            # Hash based on MJDs and errors
            mjds = self._pulsar.toas.get_mjds()
            errors = self._pulsar.toas.get_errors()

            # Handle both plain arrays and astropy quantities
            mjd_str = str(mjds)
            err_str = str(errors)
            combined = mjd_str + err_str
            return hashlib.md5(combined.encode()).hexdigest()[:8]
        except Exception:
            return ""

    def hash_residuals(self) -> str:
        """Compute hash of residuals."""
        if not self._pulsar or not self._pulsar.residuals:
            return ""

        try:
            residuals = self._pulsar.residuals.time_resids
            res_str = str(residuals)
            return hashlib.md5(res_str.encode()).hexdigest()[:8]
        except Exception:
            return ""

    # Selection methods
    @property
    def selected_mask(self) -> np.ndarray:
        """Boolean array of selected TOAs."""
        if not hasattr(self, "_selected_mask"):
            self._selected_mask = np.array([], dtype=bool)
        if self._selected_mask is None and self.is_loaded:
            self._selected_mask = np.zeros(self._pulsar.toas.ntoas, dtype=bool)
        return self._selected_mask if self._selected_mask is not None else np.array([], dtype=bool)

    @property
    def selected_toas(self) -> Any:
        """TOAs object for selected TOAs."""
        if not self.is_loaded or not hasattr(self, "_selected_mask") or self._selected_mask is None:
            return None
        return self._pulsar.toas[self._selected_mask] if np.any(self._selected_mask) else None

    def set_selection(self, mask: np.ndarray) -> None:
        """Set the selection mask for TOAs."""
        if not self.is_loaded:
            logger.warning("No TOAs loaded, cannot set selection")
            return

        if len(mask) != self._pulsar.toas.ntoas:
            logger.error(
                f"Selection mask length {len(mask)} does not match TOAs length {self._pulsar.toas.ntoas}"
            )
            return

        self._selected_mask = mask.astype(bool)
        self.selectionChanged.emit(self._selected_mask)
        logger.debug(f"Selection updated: {np.sum(self._selected_mask)} TOAs selected")

    def toggle_selection(self, index: int) -> None:
        """Toggle selection of a single TOA."""
        if not self.is_loaded:
            logger.warning("No TOAs loaded, cannot toggle selection")
            return

        if index < 0 or index >= self._pulsar.toas.ntoas:
            logger.error(f"TOA index {index} out of range [0, {self._pulsar.toas.ntoas-1}]")
            return

        # Ensure selection mask is initialized
        if not hasattr(self, "_selected_mask") or self._selected_mask is None:
            self._selected_mask = np.zeros(self._pulsar.toas.ntoas, dtype=bool)

        self._selected_mask[index] = not self._selected_mask[index]
        # Emit Qt signal
        self.selectionChanged.emit(self._selected_mask)
        logger.debug(f"TOA {index} {'selected' if self._selected_mask[index] else 'deselected'}")

    def clear_selection(self) -> None:
        """Clear all TOA selections."""
        if hasattr(self, "_selected_mask") and self._selected_mask is not None:
            self._selected_mask.fill(False)
            self.selectionChanged.emit(self._selected_mask)
            logger.debug("All TOA selections cleared")

    def select_area(self, x_min: float, x_max: float, y_min: float, y_max: float) -> None:
        """Select TOAs within a rectangular area."""
        if not self.is_loaded:
            logger.warning("No TOAs loaded, cannot select area")
            return

        # Ensure selection mask is initialized
        if not hasattr(self, "_selected_mask") or self._selected_mask is None:
            self._selected_mask = np.zeros(self._pulsar.toas.ntoas, dtype=bool)

        # Get current plot data - backends should provide consistent units
        mjd_data = self._pulsar.toas.get_mjds()
        res_data = self._pulsar.residuals.time_resids

        # Input coordinates should be in the same units as the backend data
        # The GUI is responsible for converting coordinates to match backend units
        in_area = (
            (mjd_data >= x_min) & (mjd_data <= x_max) & (res_data >= y_min) & (res_data <= y_max)
        )

        # Add to existing selection
        self._selected_mask |= in_area
        # Emit Qt signal
        self.selectionChanged.emit(self._selected_mask)
        logger.debug(f"Area selection: {np.sum(in_area)} TOAs added to selection")

    def delete_selected_toas(self) -> None:
        """Delete all selected TOAs from the dataset."""
        if not self.is_loaded or not hasattr(self, "_selected_mask") or self._selected_mask is None:
            logger.warning("No TOAs loaded or no selection, cannot delete")
            return

        if not np.any(self._selected_mask):
            logger.info("No TOAs selected for deletion")
            return

        try:
            # Get indices of selected TOAs
            selected_indices = np.where(self._selected_mask)[0]

            # Create mask for remaining TOAs
            remaining_mask = ~self._selected_mask

            # Use backend-specific TOA filtering
            if hasattr(self._pulsar.toas, "filter_toas"):
                # MockPulsar - use the new filter_toas method
                self._pulsar.toas = self._pulsar.toas.filter_toas(remaining_mask)
            else:
                # PINT - use normal subscripting
                self._pulsar.toas = self._pulsar.toas[remaining_mask]

            # Clear selection
            self._selected_mask = None

            # Recompute residuals
            logger.debug(f"Deleting {len(selected_indices)} TOAs, recomputing residuals...")
            residuals_payload = self.compute_prefit_residuals()

            # Verify data consistency
            mjd_len = len(residuals_payload.get("mjd", []))
            res_len = len(residuals_payload.get("res", []))
            if mjd_len != res_len:
                raise RuntimeError(
                    f"Data length mismatch after deletion: MJD={mjd_len}, Res={res_len}"
                )

            # Emit signals
            # Emit Qt signals
            self.toasChanged.emit()
            self.selectionChanged.emit(np.array([], dtype=bool))

            logger.info(f"Deleted {len(selected_indices)} TOAs")

        except Exception as e:
            logger.error(f"Failed to delete selected TOAs: {e}", exc_info=True)

    def delete_toa(self, index: int) -> None:
        """Delete a specific TOA by index from the dataset."""
        if not self.is_loaded:
            logger.warning("No TOAs loaded, cannot delete")
            return

        if index < 0 or index >= self._pulsar.toas.ntoas:
            logger.warning(
                f"Invalid TOA index {index}, must be between 0 and {self._pulsar.toas.ntoas-1}"
            )
            return

        try:
            # Create mask to keep all TOAs except the one at index
            keep_mask = np.ones(self._pulsar.toas.ntoas, dtype=bool)
            keep_mask[index] = False

            # Use backend-specific TOA filtering
            if hasattr(self._pulsar.toas, "filter_toas"):
                # MockPulsar - use the new filter_toas method
                self._pulsar.toas = self._pulsar.toas.filter_toas(keep_mask)
            else:
                # PINT - use normal subscripting
                self._pulsar.toas = self._pulsar.toas[keep_mask]

            # Clear selection if it exists
            if hasattr(self, "_selected_mask") and self._selected_mask is not None:
                logger.debug("Clearing selection mask due to TOA deletion")
                self._selected_mask = None

            # Recompute residuals to ensure consistency
            logger.debug(f"Deleting TOA at index {index}, recomputing residuals...")
            residuals_payload = self.compute_prefit_residuals()

            # Verify data consistency
            mjd_len = len(residuals_payload.get("mjd", []))
            res_len = len(residuals_payload.get("res", []))
            if mjd_len != res_len:
                raise RuntimeError(
                    f"Data length mismatch after deletion: MJD={mjd_len}, Res={res_len}"
                )

            # Emit signals
            self.toasChanged.emit()
            self.selectionChanged.emit(np.array([], dtype=bool))

            logger.info(f"Deleted TOA at index {index}")

        except Exception as e:
            logger.error(f"Failed to delete TOA at index {index}: {e}", exc_info=True)
            raise

    # ============================================================================
    # FITTING FUNCTIONALITY
    # ============================================================================

    # Qt signals for fitting
    fitCompleted = pyqtSignal(dict)  # Fit results with units
    parameterValuesChanged = pyqtSignal(dict)  # Parameter changes with units
    modelStateChanged = pyqtSignal(str)  # "prefit" or "postfit"

    def fit_model(
        self, selected_parameters: list[str], fitting_options: dict[str, Any]
    ) -> dict[str, Any]:
        """Perform PINT fitting with selected parameters and options.

        This method is a thin wrapper around the backend's fit() method,
        ensuring units are preserved throughout the process.

        Args:
            selected_parameters: List of parameter names to fit
            fitting_options: Dictionary of fitting options

        Returns:
            Dictionary containing fit results with units preserved

        Raises:
            RuntimeError: If no backend is available
            ValueError: If parameters or options are invalid
        """
        if not self._pulsar:
            raise RuntimeError("No backend available for fitting")

        # Validate backend type
        if self._backend_type not in ["pint", "mock"]:
            raise ValueError("Invalid backend")

        # Validate parameters
        if not selected_parameters:
            raise ValueError("No parameters selected for fitting")

        # Get available parameters from backend
        available_params = list(self._pulsar.get_parameter_values().keys())
        for param in selected_parameters:
            if param not in available_params:
                raise ValueError(f"Invalid parameter: {param}")

        # Validate fitter
        fitter = fitting_options.get("fitter", "GLSFitter")
        valid_fitters = [
            "GLSFitter",
            "WLSFitter",
            "PowellFitter",
            "DownhillWLSFitter",
            "DownhillGLSFitter",
        ]
        if fitter not in valid_fitters:
            raise ValueError(f"Invalid fitter: {fitter}")

        try:
            # Store pre-fit model state BEFORE fitting
            if hasattr(self._pulsar.model, "copy"):
                self._prefit_model = self._pulsar.model.copy()
            else:
                # Fallback: create a reference to the current model
                self._prefit_model = self._pulsar.model

            # Extract fitter type and pass it correctly
            fitter_type = fitting_options.pop("fitter", "GLSFitter")

            # Filter out GUI-specific options that fitters don't understand
            fitter_kwargs = {
                k: v
                for k, v in fitting_options.items()
                if k not in ["subtract_mean", "random_models", "iterations"]
            }

            # Delegate to backend with units preservation
            fit_results = self._pulsar.fit(
                params=selected_parameters, fitter_type=fitter_type, **fitter_kwargs
            )

            # Update internal state
            self._is_fitted = True
            # Post-fit model is the current model (updated by fitter)
            self._postfit_model = self._pulsar.model
            self._fit_statistics = fit_results.get("statistics", {})

            # Emit signals with units-preserved data
            self.fitCompleted.emit(fit_results)
            self.parameterValuesChanged.emit(fit_results.get("parameters", {}))
            self.modelStateChanged.emit("postfit")

            return fit_results

        except Exception as e:
            logger.error(f"Fitting failed: {e}", exc_info=True)
            raise

    def get_postfit_residuals(self) -> dict[str, Any]:
        """Get post-fit residuals with units preserved.

        Returns:
            Dictionary containing post-fit residuals with units

        Raises:
            RuntimeError: If no fit has been performed
        """
        if not self._is_fitted:
            raise RuntimeError("No fit performed")

        if not self._pulsar:
            raise RuntimeError("No backend available")

        # Use backend to compute post-fit residuals
        residuals = self._pulsar.compute_residuals()

        return {
            "mjd": residuals["mjd"],  # Keep as Quantity
            "res": residuals["res"],  # Keep as Quantity
            "err": residuals["err"],  # Keep as Quantity
            "type": "postfit",
            "statistics": self._fit_statistics,
            "n": len(residuals["mjd"]),
            "rms_us": 0.0,  # Will be calculated by the plot widget
        }

    def get_prefit_residuals(self) -> dict[str, Any]:
        """Get pre-fit residuals with units preserved.

        Returns:
            Dictionary containing pre-fit residuals with units
        """
        if not self._pulsar:
            raise RuntimeError("No backend available")

        # Use backend to compute pre-fit residuals
        residuals = self._pulsar.compute_residuals()

        return {
            "mjd": residuals["mjd"],  # Keep as Quantity
            "res": residuals["res"],  # Keep as Quantity
            "err": residuals["err"],  # Keep as Quantity
            "type": "prefit",
            "statistics": None,
            "n": len(residuals["mjd"]),
            "rms_us": 0.0,  # Will be calculated by the plot widget
        }

    def _ensure_posepoch_for_astrometry(self) -> None:
        """Ensure POSEPOCH is defined when fitting astrometric parameters.

        PINT requires POSEPOCH to be defined when fitting proper motion parameters
        (PMRA, PMDEC) or parallax (PX). If not defined, it defaults to PEPOCH.
        """
        if not self._pulsar or not self._pulsar.model:
            return

        model = self._pulsar.model

        # Check if we have astrometric parameters that are free
        astrometric_params = ["PMRA", "PMDEC", "PX"]
        has_free_astrometric = any(
            param_name in model.free_params for param_name in astrometric_params
        )

        if has_free_astrometric:
            # Check if POSEPOCH is defined
            if not hasattr(model, "POSEPOCH") or model.POSEPOCH.quantity is None:
                # Set POSEPOCH to PEPOCH if available
                if hasattr(model, "PEPOCH") and model.PEPOCH.quantity is not None:
                    try:
                        from pint.models.parameter import floatParameter

                        # Create POSEPOCH parameter with PEPOCH value
                        posepoch = floatParameter(
                            name="POSEPOCH",
                            value=model.PEPOCH.quantity.value,
                            units=model.PEPOCH.units,
                            description="Position epoch",
                            frozen=True,
                        )

                        # Add to model
                        model.add_param(posepoch, setup=True)
                        logger.debug(
                            f"Set POSEPOCH = {model.PEPOCH.quantity.value} for astrometric fitting"
                        )

                    except Exception as e:
                        logger.warning(f"Failed to set POSEPOCH: {e}")
                        # Try to set it directly
                        try:
                            model.POSEPOCH.value = model.PEPOCH.value
                            model.POSEPOCH.frozen = True
                            logger.debug(
                                f"Set POSEPOCH = {model.PEPOCH.value} for astrometric fitting"
                            )
                        except Exception as e2:
                            logger.error(f"Failed to set POSEPOCH directly: {e2}")

    def get_parameter_values(self) -> dict[str, Any]:
        """Get current parameter values with units preserved.

        Returns:
            Dictionary mapping parameter names to their values with units
        """
        if not self._pulsar:
            raise RuntimeError("No backend available")

        # Get parameters from backend with units preserved
        return self._pulsar.get_parameter_values()

    def update_parameter_states(self, selected_parameters: list[str]) -> None:
        """Update parameter states (frozen/unfrozen).

        Args:
            selected_parameters: List of parameters to unfreeze (others will be frozen)
        """
        if not self._pulsar:
            raise RuntimeError("No backend available")

        # Delegate to backend
        self._pulsar.update_parameter_states(selected_parameters)

    def revert_to_prefit(self) -> None:
        """Revert to pre-fit state.

        Raises:
            RuntimeError: If no pre-fit state is available
        """
        if not self._is_fitted:
            raise RuntimeError("No pre-fit state")

        if not self._prefit_model:
            raise RuntimeError("No pre-fit model available")

        # Restore pre-fit model
        self._pulsar.model = self._prefit_model
        self._is_fitted = False
        self._postfit_model = None
        self._fit_statistics = None

        # Emit signals
        self.modelStateChanged.emit("prefit")

    def reset_to_original(self) -> None:
        """Reset to original state.

        Raises:
            RuntimeError: If no original state is available
        """
        if not self._is_fitted:
            raise RuntimeError("No original state")

        # Reset to original state (reload data)
        if self._backend_type == "mock":
            # For mock backend, reload mock data
            self.load_mock_data()
        elif self._par_path and self._tim_path:
            # For PINT backend, reload original files
            self.load(self._par_path, self._tim_path)
        else:
            # If no original files, just clear fit state
            self._is_fitted = False
            self._prefit_model = None
            self._postfit_model = None
            self._fit_statistics = None

        # Emit signals
        self.modelStateChanged.emit("prefit")

    @property
    def is_fitted(self) -> bool:
        """Whether a fit has been performed."""
        return getattr(self, "_is_fitted", False)

    @property
    def prefit_model(self) -> Any:
        """The pre-fit model state."""
        return getattr(self, "_prefit_model", None)

    @property
    def postfit_model(self) -> Any:
        """The post-fit model state."""
        return getattr(self, "_postfit_model", None)

    @property
    def fit_statistics(self) -> dict[str, Any] | None:
        """The fit statistics."""
        return getattr(self, "_fit_statistics", None)
