"""Core pulsar data model using PINT (GUI-agnostic)."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import numpy as np
from PyQt6.QtCore import QObject, pyqtSignal

from ..logging_config import get_logger
from ..mocks import generate_mock_pulsar_data

logger = get_logger(__name__)

# Try to import PINT, handle gracefully if not available
try:
    import astropy.units as u  # type: ignore[import-untyped]
    import pint  # type: ignore[import-untyped]
    from pint.fitter import (  # type: ignore[import-untyped]  # type: ignore[import-untyped]  # type: ignore[import-untyped]
        DownhillGLSFitter,
        DownhillWLSFitter,
        Fitter,  # type: ignore[import-untyped]
        GLSFitter,
        PowellFitter,
        WidebandDownhillFitter,
        WidebandLMFitter,
        WidebandTOAFitter,
        WLSFitter,
    )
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

        class fitter:
            class Fitter:
                def __init__(self, *args: Any, **kwargs: Any) -> None:
                    raise ImportError("PINT not available")

    # Create module-like objects
    pint = _DummyPint()
    get_model_and_toas = pint.models.get_model_and_toas
    Residuals = pint.residuals.Residuals
    Fitter = pint.fitter.Fitter
    GLSFitter = Fitter
    WLSFitter = Fitter
    WidebandTOAFitter = Fitter
    WidebandDownhillFitter = Fitter
    WidebandLMFitter = Fitter
    DownhillWLSFitter = Fitter
    DownhillGLSFitter = Fitter
    PowellFitter = Fitter
    u = None


class PulsarModel(QObject):
    """Core model for pulsar data loaded from PAR+TIM files (GUI-agnostic)."""

    # Qt signals
    selectionChanged = pyqtSignal(np.ndarray)  # Boolean array of selected TOAs
    residualsChanged = pyqtSignal(dict)  # Residuals data
    modelChanged = pyqtSignal()  # Model parameters changed
    toasChanged = pyqtSignal()  # TOA data changed

    # Fitting signals
    fitCompleted = pyqtSignal(dict)  # Fit results
    parameterValuesChanged = pyqtSignal(dict)  # Parameter value changes
    modelStateChanged = pyqtSignal(str)  # "prefit" or "postfit"
    statisticsUpdated = pyqtSignal(dict)  # Fit statistics
    residualsTypeChanged = pyqtSignal(str)  # "prefit" or "postfit"

    def __init__(self, parent: QObject | None = None) -> None:
        """Initialize the pulsar model.

        Args:
            parent: Optional parent QObject
        """
        super().__init__(parent)
        self._model: Any = None
        self._toas: Any = None
        self._residuals: Any = None
        self._par_path: str | None = None
        self._tim_path: str | None = None

        # Fitting state
        self._is_fitted: bool = False
        self._prefit_model: Any = None
        self._postfit_model: Any = None
        self._original_model: Any = None
        self._fitted_parameters: list[str] = []
        self._fitter: Any = None
        self._fit_method: str = "GLSFitter"
        self._subtract_mean: bool = False

    @property
    def model(self) -> Any:
        """The loaded timing model."""
        return self._model

    @property
    def toas(self) -> Any:
        """The loaded TOAs."""
        return self._toas

    @property
    def residuals(self) -> Any:
        """The pre-fit residuals."""
        return self._residuals

    @property
    def par_path(self) -> str | None:
        """Path to the loaded PAR file."""
        return self._par_path

    @property
    def tim_path(self) -> str | None:
        """Path to the loaded TIM file."""
        return self._tim_path

    @property
    def is_loaded(self) -> bool:
        """True if both PAR and TIM files are loaded."""
        return self._model is not None and self._toas is not None

    @property
    def is_fitted(self) -> bool:
        """True if the model has been fitted."""
        return self._is_fitted

    @property
    def prefit_model(self) -> Any:
        """The pre-fit model."""
        return self._prefit_model

    @property
    def postfit_model(self) -> Any:
        """The post-fit model."""
        return self._postfit_model

    @property
    def fit_statistics(self) -> dict[str, Any]:
        """Get current fit statistics."""
        if not self._is_fitted:
            return {}

        if self._fitter is None:
            return {}

        try:
            return {
                "chi2": float(self._fitter.resids.chi2),
                "dof": int(self._fitter.resids.dof),
                "reduced_chi2": (
                    float(self._fitter.resids.chi2 / self._fitter.resids.dof)
                    if self._fitter.resids.dof > 0
                    else 0.0
                ),
                "rms": float(self._fitter.resids.rms_weighted()),
                "ntoa": len(self._toas),
                "npar": len(self._fitted_parameters),
            }
        except Exception as e:
            logger.warning(f"Failed to get fit statistics: {e}")
            return {}

    def get_data(self) -> Any:
        """Get the current data."""
        return {
            "model": self._model,
            "toas": self._toas,
            "residuals": self._residuals,
            "par_path": self._par_path,
            "tim_path": self._tim_path,
        }

    def load(
        self, par_path: str, tim_path: str, fitter: str = "auto", ephem: str | None = None
    ) -> None:
        """Load PAR and TIM files using PINT.

        Args:
            par_path: Path to PAR file
            tim_path: Path to TIM file
            fitter: Fitter type (default: "auto")
            ephem: Ephemeris to use (default: None for PINT default)
        """
        if not PINT_AVAILABLE:
            raise ImportError("PINT is not available")

        try:
            par_path = str(Path(par_path).resolve())
            tim_path = str(Path(tim_path).resolve())

            logger.info(f"Loading PAR file: {par_path}")
            logger.info(f"Loading TIM file: {tim_path}")

            # Use PINT's robust loading function
            self._model, self._toas = get_model_and_toas(par_path, tim_path)

            self._par_path = par_path
            self._tim_path = tim_path

            logger.info(f"Successfully loaded model: {self._model.PSR.value}")
            logger.info(f"Loaded {len(self._toas)} TOAs")

            # Initialize fitting state
            self._is_fitted = False
            self._prefit_model = self._model.copy() if hasattr(self._model, "copy") else self._model
            self._postfit_model = None
            self._original_model = (
                self._model.copy() if hasattr(self._model, "copy") else self._model
            )
            self._fitted_parameters = []
            self._fitter = None

            # Initialize selection mask
            self._selected_mask = np.zeros(len(self._toas), dtype=bool)
            logger.debug(f"Initialized selection mask for {len(self._toas)} TOAs")

            # Emit Qt signals
            self.modelChanged.emit()
            self.toasChanged.emit()
            self.selectionChanged.emit(self._selected_mask)
            self.modelStateChanged.emit("prefit")

            # Compute and emit residuals
            self.compute_prefit_residuals()

        except Exception as e:
            logger.error(f"Failed to load project: {e}", exc_info=True)
            self.clear()
            raise

    def load_mock_data(self) -> None:
        """Load mock pulsar data for testing purposes.

        This method generates synthetic pulsar data with predefined characteristics:
        - 100 TOAs in the range [54000, 60000] seconds
        - Residuals following a sine function: sin(TOA * π * 2 / 2000) * 1e-7
        - Constant errors of 1e-7 seconds
        """
        try:
            logger.info("Loading mock pulsar data for testing")

            # Generate mock data
            self._model, self._toas, self._residuals = generate_mock_pulsar_data()

            # Set mock paths
            self._par_path = "MOCK_PAR"
            self._tim_path = "MOCK_TIM"

            logger.info(f"Successfully loaded mock model: {self._model.PSR.value}")
            logger.info(f"Loaded {len(self._toas)} mock TOAs")

            # Initialize selection mask
            self._selected_mask = np.zeros(len(self._toas), dtype=bool)
            logger.debug(f"Initialized selection mask for {len(self._toas)} mock TOAs")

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
            # Check if we're using mock data
            if self._par_path == "MOCK_PAR" and self._tim_path == "MOCK_TIM":
                # For mock data, use cached residuals for initial load
                # Only recompute if residuals don't exist or TOA count changed
                if self._residuals is None or len(
                    self._residuals.time_resids.to("us").value
                ) != len(self._toas):
                    # Recompute residuals for mock data when needed
                    try:
                        self._residuals = Residuals(self._toas, self._model)
                    except AttributeError:
                        # MockModel doesn't have components, use existing residuals if available
                        logger.warning(
                            "MockModel incompatible with Residuals, using existing residuals"
                        )
                        if self._residuals is not None:
                            # Use existing residuals
                            mjd = self._toas.get_mjds().value
                            res_us = self._residuals.time_resids.to("us").value
                            err_us = self._toas.get_errors().to("us").value
                            rms_us = float(np.sqrt(np.mean(res_us**2)))
                            n = len(mjd)
                            payload = {
                                "mjd": mjd,
                                "res": res_us,
                                "err": err_us,
                                "rms_us": rms_us,
                                "n": n,
                            }
                            self.residualsChanged.emit(payload)
                            return payload
                        else:
                            # No existing residuals, create dummy ones
                            logger.warning(
                                "No existing residuals available, creating dummy residuals"
                            )
                            mjd = self._toas.get_mjds().value
                            res_us = np.zeros_like(mjd)
                            err_us = self._toas.get_errors().to("us").value
                            rms_us = 0.0
                            n = len(mjd)
                            payload = {
                                "mjd": mjd,
                                "res": res_us,
                                "err": err_us,
                                "rms_us": rms_us,
                                "n": n,
                            }
                            self.residualsChanged.emit(payload)
                            return payload

                # Use cached residuals for mock data
                mjd = self._toas.get_mjds().value
                res_us = self._residuals.time_resids.to("us").value
                err_us = self._toas.get_errors().to("us").value

                # Compute RMS
                rms_us = float(np.sqrt(np.mean(res_us**2)))
                n = len(mjd)

                payload = {"mjd": mjd, "res": res_us, "err": err_us, "rms_us": rms_us, "n": n}
            else:
                # For real PINT data, compute residuals
                self._residuals = Residuals(self._toas, self._model)

                # Extract data as plain numpy arrays
                mjd = self._toas.get_mjds().value  # Convert to plain numpy array
                res_us = self._residuals.time_resids.to("us").value  # Convert to microseconds
                err_us = self._toas.get_errors().to("us").value  # Convert to microseconds

                # Compute RMS
                rms_us = float(np.sqrt(np.mean(res_us**2)))
                n = len(mjd)

                payload = {"mjd": mjd, "res": res_us, "err": err_us, "rms_us": rms_us, "n": n}

            logger.info(f"Computed residuals: {n} points, RMS = {rms_us:.2f} μs")

            # Emit Qt signal
            self.residualsChanged.emit(payload)

            return payload

        except Exception as e:
            logger.error(f"Failed to compute residuals: {e}", exc_info=True)
            return {}

    def clear(self) -> None:
        """Clear loaded data."""
        self._model = None
        self._toas = None
        self._residuals = None
        self._par_path = None
        self._tim_path = None
        self._selected_mask = None

    def hash_model_params(self) -> str:
        """Compute hash of model parameters."""
        if not self._model:
            return ""

        try:
            # Get model parameters as string and hash
            model_str = str(self._model.params)
            return hashlib.md5(model_str.encode()).hexdigest()[:8]
        except Exception:
            return ""

    def hash_toas(self) -> str:
        """Compute hash of TOAs."""
        if not self._toas:
            return ""

        try:
            # Hash based on MJDs and errors
            mjd_str = str(self._toas.get_mjds().value)
            err_str = str(self._toas.get_errors().value)
            combined = mjd_str + err_str
            return hashlib.md5(combined.encode()).hexdigest()[:8]
        except Exception:
            return ""

    def hash_residuals(self) -> str:
        """Compute hash of residuals."""
        if not self._residuals:
            return ""

        try:
            res_str = str(self._residuals.time_resids.value)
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
            self._selected_mask = np.zeros(len(self._toas), dtype=bool)
        return self._selected_mask if self._selected_mask is not None else np.array([], dtype=bool)

    @property
    def selected_toas(self) -> Any:
        """PINT TOAs object for selected TOAs."""
        if not self.is_loaded or not hasattr(self, "_selected_mask") or self._selected_mask is None:
            return None
        return self._toas[self._selected_mask] if np.any(self._selected_mask) else None

    def set_selection(self, mask: np.ndarray) -> None:
        """Set the selection mask for TOAs."""
        if not self.is_loaded:
            logger.warning("No TOAs loaded, cannot set selection")
            return

        if len(mask) != len(self._toas):
            logger.error(
                f"Selection mask length {len(mask)} does not match TOAs length {len(self._toas)}"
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

        if index < 0 or index >= len(self._toas):
            logger.error(f"TOA index {index} out of range [0, {len(self._toas)-1}]")
            return

        # Ensure selection mask is initialized
        if not hasattr(self, "_selected_mask") or self._selected_mask is None:
            self._selected_mask = np.zeros(len(self._toas), dtype=bool)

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
            self._selected_mask = np.zeros(len(self._toas), dtype=bool)

        # Get current plot data
        mjd = self._toas.get_mjds().value
        res_us = self._residuals.time_resids.to("us").value

        # Find TOAs within the area
        in_area = (mjd >= x_min) & (mjd <= x_max) & (res_us >= y_min) & (res_us <= y_max)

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

            # Update TOAs to only include remaining ones
            self._toas = self._toas[remaining_mask]

            # Clear selection
            self._selected_mask = None

            # Recompute residuals
            logger.debug(f"Deleting {len(selected_indices)} TOAs, recomputing residuals...")
            residuals_payload = self.compute_prefit_residuals()

            # Verify data consistency
            mjd_len = len(residuals_payload.get("mjd", []))
            res_len = len(residuals_payload.get("res", []))
            if mjd_len != res_len:
                logger.error(f"Data length mismatch after deletion: MJD={mjd_len}, Res={res_len}")
                # This should not happen - investigate the issue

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

        if index < 0 or index >= len(self._toas):
            logger.warning(f"Invalid TOA index {index}, must be between 0 and {len(self._toas)-1}")
            return

        try:
            # Create mask to keep all TOAs except the one at index
            keep_mask = np.ones(len(self._toas), dtype=bool)
            keep_mask[index] = False

            # For mock data, update residuals BEFORE updating TOAs to avoid length mismatch
            if self._par_path == "MOCK_PAR" and self._tim_path == "MOCK_TIM":
                if self._residuals is not None:
                    # Remove the deleted TOA from residuals by creating a mask
                    residuals_length = len(self._residuals.time_resids.to("us").value)
                    toas_length = len(self._toas)
                    logger.debug(
                        f"Residuals length: {residuals_length}, TOAs length: {toas_length}"
                    )

                    if residuals_length == toas_length:
                        # Filter residuals using the same mask as TOAs
                        from pylk.core.mocks.data_generator import MockResiduals

                        # Get residuals in microseconds, filter, then convert back to seconds for MockResiduals
                        filtered_residuals_us = self._residuals.time_resids.to("us").value[
                            keep_mask
                        ]
                        filtered_residuals_s = (
                            filtered_residuals_us / 1e6
                        )  # Convert back to seconds
                        self._residuals = MockResiduals(filtered_residuals_s)
                        logger.debug(
                            f"Updated mock residuals: removed TOA at index {index}, converted us->s"
                        )
                    else:
                        logger.warning(
                            f"Length mismatch: residuals={residuals_length}, toas={toas_length}, skipping residual filtering"
                        )

            # Update TOAs to only include remaining ones
            self._toas = self._toas[keep_mask]

            # Clear selection if it exists
            if hasattr(self, "_selected_mask") and self._selected_mask is not None:
                # Adjust selection mask to account for deleted TOA
                if index < len(self._selected_mask):
                    # Remove the deleted TOA from selection mask
                    self._selected_mask = np.concatenate(
                        [self._selected_mask[:index], self._selected_mask[index + 1 :]]
                    )
                else:
                    # If index is beyond selection mask, just clear it
                    self._selected_mask = None

            # Recompute residuals
            logger.debug(f"Deleting TOA at index {index}, recomputing residuals...")
            # For mock data, we already updated residuals above, so just compute normally
            if self._par_path == "MOCK_PAR" and self._tim_path == "MOCK_TIM":
                # For mock data, compute residuals normally (already filtered above)
                residuals_payload = self.compute_prefit_residuals()
            else:
                # For real data, compute normally
                residuals_payload = self.compute_prefit_residuals()

            # Verify data consistency
            mjd_len = len(residuals_payload.get("mjd", []))
            res_len = len(residuals_payload.get("res", []))
            if mjd_len != res_len:
                logger.error(f"Data length mismatch after deletion: MJD={mjd_len}, Res={res_len}")
                # This should not happen - investigate the issue

            # Emit signals
            self.toasChanged.emit()
            if hasattr(self, "_selected_mask") and self._selected_mask is not None:
                self.selectionChanged.emit(self._selected_mask)
            else:
                self.selectionChanged.emit(np.array([], dtype=bool))

            logger.info(f"Deleted TOA at index {index}")

        except Exception as e:
            logger.error(f"Failed to delete TOA at index {index}: {e}", exc_info=True)

    def fit_model(
        self, selected_parameters: list[str], fitting_options: dict[str, Any]
    ) -> dict[str, Any]:
        """Perform PINT fitting with selected parameters and options.

        Args:
            selected_parameters: List of parameter names to fit
            fitting_options: Dictionary of fitting options

        Returns:
            Dictionary with fit results including statistics and parameter changes
        """
        if not PINT_AVAILABLE:
            raise ImportError("PINT is not available")

        if not self.is_loaded:
            raise RuntimeError("No model or TOAs loaded")

        try:
            logger.info(f"Starting fit with parameters: {selected_parameters}")

            # Set fitter and options
            fitter_name = fitting_options.get("fitter", "GLSFitter")
            subtract_mean = fitting_options.get("subtract_mean", False)
            random_models = fitting_options.get("random_models", False)

            # Configure model
            self._fit_method = fitter_name
            self._subtract_mean = subtract_mean

            # Get selected TOAs
            selected_toas = self._get_selected_toas()

            # Create fitter based on TOA type and user selection
            fitter_class = self._select_fitter(selected_toas, fitter_name)
            self._fitter = fitter_class(selected_toas, self._model)

            # Set subtract mean option
            if hasattr(self._fitter, "subtract_mean"):
                self._fitter.subtract_mean = subtract_mean

            # Perform fit
            logger.info(f"Fitting with {fitter_class.__name__}")
            self._fitter.fit_toas()

            # Update model state
            self._is_fitted = True
            self._fitted_parameters = selected_parameters.copy()
            self._postfit_model = (
                self._model.copy() if hasattr(self._model, "copy") else self._model
            )

            # Handle random models if requested
            if random_models:
                logger.info("Generating random models")
                self._fitter.random_models()

            # Get fit results
            fit_results = self._get_fit_results()

            # Emit signals
            self.fitCompleted.emit(fit_results)
            self.modelStateChanged.emit("postfit")
            self.parameterValuesChanged.emit(self._get_parameter_values())
            self.statisticsUpdated.emit(fit_results["statistics"])

            logger.info("Fit completed successfully")
            return fit_results

        except Exception as e:
            logger.error(f"Fitting failed: {e}", exc_info=True)
            self._handle_fit_error(e)
            raise

    def get_postfit_residuals(self) -> dict[str, Any]:
        """Get post-fit residuals data.

        Returns:
            Dictionary with post-fit residuals data
        """
        if not self._is_fitted:
            raise RuntimeError("Model has not been fitted")

        if self._fitter is None:
            raise RuntimeError("No fitter available")

        try:
            # Get post-fit residuals from fitter
            postfit_residuals = self._fitter.resids

            # Convert to microseconds
            res_us = postfit_residuals.time_resids.to(u.us).value
            err_us = self._toas.get_errors().to(u.us).value
            mjd = self._toas.get_mjds().value

            # Calculate statistics
            rms_us = float(postfit_residuals.rms_weighted())
            chi2 = float(postfit_residuals.chi2)
            dof = int(postfit_residuals.dof)

            return {
                "mjd": mjd,
                "res": res_us,
                "err": err_us,
                "rms_us": rms_us,
                "chi2": chi2,
                "dof": dof,
                "reduced_chi2": chi2 / dof if dof > 0 else 0.0,
                "ntoa": len(res_us),
                "npar": len(self._fitted_parameters),
                "type": "postfit",
            }

        except Exception as e:
            logger.error(f"Failed to get post-fit residuals: {e}", exc_info=True)
            raise

    def get_parameter_values(self) -> dict[str, Any]:
        """Get current parameter values.

        Returns:
            Dictionary with parameter names and values
        """
        if not self.is_loaded:
            return {}

        try:
            param_values = {}
            for param_name in self._model.params:
                if hasattr(self._model, param_name):
                    param = getattr(self._model, param_name)
                    if hasattr(param, "value"):
                        param_values[param_name] = {
                            "value": float(param.value) if param.value is not None else None,
                            "frozen": bool(param.frozen),
                            "uncertainty": (
                                float(param.uncertainty)
                                if hasattr(param, "uncertainty") and param.uncertainty is not None
                                else None
                            ),
                        }
            return param_values

        except Exception as e:
            logger.error(f"Failed to get parameter values: {e}", exc_info=True)
            return {}

    def update_parameter_states(self, selected_parameters: list[str]) -> None:
        """Update parameter frozen/unfrozen states based on selection.

        Args:
            selected_parameters: List of parameter names to unfreeze
        """
        if not self.is_loaded:
            return

        try:
            # Get all fittable parameters
            fittable_params = (
                self._model.fittable_params if hasattr(self._model, "fittable_params") else []
            )

            # Update parameter states
            for param_name in fittable_params:
                if hasattr(self._model, param_name):
                    param = getattr(self._model, param_name)
                    if hasattr(param, "frozen"):
                        # Unfreeze if in selected parameters, freeze otherwise
                        param.frozen = param_name not in selected_parameters
                        logger.debug(
                            f"Parameter {param_name} {'unfrozen' if not param.frozen else 'frozen'}"
                        )

            logger.info(
                f"Updated parameter states for {len(selected_parameters)} selected parameters"
            )

        except Exception as e:
            logger.error(f"Failed to update parameter states: {e}", exc_info=True)

    def revert_to_prefit(self) -> None:
        """Revert to pre-fit state."""
        if not self._is_fitted:
            return

        try:
            logger.info("Reverting to pre-fit state")

            # Restore pre-fit model
            self._model = (
                self._prefit_model.copy()
                if hasattr(self._prefit_model, "copy")
                else self._prefit_model
            )
            self._is_fitted = False
            self._postfit_model = None
            self._fitted_parameters = []
            self._fitter = None

            # Recompute pre-fit residuals
            self.compute_prefit_residuals()

            # Emit signals
            self.modelStateChanged.emit("prefit")
            self.parameterValuesChanged.emit(self._get_parameter_values())

            logger.info("Reverted to pre-fit state")

        except Exception as e:
            logger.error(f"Failed to revert to pre-fit state: {e}", exc_info=True)

    def reset_to_original(self) -> None:
        """Reset to original loaded state."""
        try:
            logger.info("Resetting to original state")

            # Restore original model
            self._model = (
                self._original_model.copy()
                if hasattr(self._original_model, "copy")
                else self._original_model
            )
            self._is_fitted = False
            self._prefit_model = self._model.copy() if hasattr(self._model, "copy") else self._model
            self._postfit_model = None
            self._fitted_parameters = []
            self._fitter = None

            # Clear selection
            self.clear_selection()

            # Recompute pre-fit residuals
            self.compute_prefit_residuals()

            # Emit signals
            self.modelStateChanged.emit("prefit")
            self.parameterValuesChanged.emit(self._get_parameter_values())

            logger.info("Reset to original state")

        except Exception as e:
            logger.error(f"Failed to reset to original state: {e}", exc_info=True)

    def _get_selected_toas(self) -> Any:
        """Get selected TOAs for fitting."""
        if not hasattr(self, "_selected_mask") or self._selected_mask is None:
            return self._toas

        # Return selected TOAs
        return self._toas[self._selected_mask] if np.any(self._selected_mask) else self._toas

    def _select_fitter(self, toas: Any, fitter_name: str) -> Any:
        """Select appropriate fitter based on TOA type and user selection."""
        # Wideband fitters
        wb_fitters = ["WidebandTOAFitter", "WidebandDownhillFitter", "WidebandLMFitter"]
        # Narrowband fitters
        nb_fitters = [
            "WLSFitter",
            "GLSFitter",
            "PowellFitter",
            "DownhillWLSFitter",
            "DownhillGLSFitter",
        ]

        # Check if TOAs are wideband
        is_wideband = hasattr(toas, "is_wideband") and toas.is_wideband

        if is_wideband:
            if fitter_name in wb_fitters:
                return globals()[fitter_name]
            else:
                return WidebandTOAFitter  # Default wideband fitter
        else:
            if fitter_name in nb_fitters:
                return globals()[fitter_name]
            else:
                return GLSFitter  # Default narrowband fitter

    def _get_fit_results(self) -> dict[str, Any]:
        """Get comprehensive fit results."""
        if not self._is_fitted or self._fitter is None:
            return {"success": False}

        try:
            # Get statistics
            stats = self.fit_statistics

            # Get parameter changes (simplified for now)
            param_changes = {}
            for param_name in self._fitted_parameters:
                param_changes[param_name] = {
                    "old": 0.0,  # Placeholder - would need to track original values
                    "new": 1.0,  # Placeholder - would need to get actual new values
                }

            return {
                "success": True,
                "statistics": stats,
                "parameter_changes": param_changes,
                "fitted_parameters": self._fitted_parameters,
                "fitter": self._fit_method,
            }

        except Exception as e:
            logger.error(f"Failed to get fit results: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def _handle_fit_error(self, error: Exception) -> None:
        """Handle fitting errors gracefully."""
        error_msg = str(error)
        logger.error(f"Fitting error: {error_msg}")

        # Categorize errors
        if "convergence" in error_msg.lower():
            logger.warning("Fitting failed to converge. Try different parameters or fitter.")
        elif "singular" in error_msg.lower():
            logger.warning("Singular matrix encountered. Check parameter selection.")
        else:
            logger.warning(f"Fitting failed: {error_msg}")
