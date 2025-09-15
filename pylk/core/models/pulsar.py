"""Core pulsar data model using PINT (GUI-agnostic)."""

from __future__ import annotations

import hashlib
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
        """
        super().__init__(parent)
        self._backend_type = backend
        self._pulsar: BasePulsar | None = None
        self._par_path: str | None = None
        self._tim_path: str | None = None
        self._selected_mask: np.ndarray | None = None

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

    def load(
        self, par_path: str, tim_path: str, fitter: str = "auto", ephem: str | None = None
    ) -> None:
        """Load PAR and TIM files using the current backend.

        Args:
            par_path: Path to PAR file
            tim_path: Path to TIM file
            fitter: Fitter type (default: "auto")
            ephem: Ephemeris to use (default: None for PINT default)
        """
        try:
            par_path = str(Path(par_path).resolve())
            tim_path = str(Path(tim_path).resolve())

            logger.info(f"Loading PAR file: {par_path}")
            logger.info(f"Loading TIM file: {tim_path}")
            logger.info(f"Using backend: {self._backend_type}")

            # Create backend-specific pulsar
            if self._backend_type == "pint":
                self._pulsar = PintPulsar(par_path=par_path, tim_path=tim_path)
            elif self._backend_type == "mock":
                raise ValueError(
                    "Mock backend cannot load from files - use load_mock_data() instead"
                )
            else:
                raise ValueError(f"Unknown backend type: {self._backend_type}")

            self._par_path = par_path
            self._tim_path = tim_path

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
            mjd_str = str(mjds.value if hasattr(mjds, "value") else mjds)
            err_str = str(errors.value if hasattr(errors, "value") else errors)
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
            res_str = str(residuals.value if hasattr(residuals, "value") else residuals)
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

        # Get current plot data - handle both Astropy quantities and plain arrays
        mjd_data = self._pulsar.toas.get_mjds()
        res_data = self._pulsar.residuals.time_resids

        # Extract MJDs (always in days)
        mjd = mjd_data.value if hasattr(mjd_data, "value") else mjd_data

        # Convert residuals to microseconds BEFORE extracting value
        if hasattr(res_data, "to"):
            res_us = res_data.to("us").value  # Convert to microseconds then extract
        else:
            res_us = res_data.value if hasattr(res_data, "value") else res_data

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

        if index < 0 or index >= self._pulsar.toas.ntoas:
            logger.warning(
                f"Invalid TOA index {index}, must be between 0 and {self._pulsar.toas.ntoas-1}"
            )
            return

        try:
            # Create mask to keep all TOAs except the one at index
            keep_mask = np.ones(self._pulsar.toas.ntoas, dtype=bool)
            keep_mask[index] = False

            # For mock data, update residuals BEFORE updating TOAs to avoid length mismatch
            if self._par_path == "MOCK_PAR" and self._tim_path == "MOCK_TIM":
                if self._pulsar.residuals is not None:
                    # Remove the deleted TOA from residuals by creating a mask
                    residuals_length = len(self._pulsar.residuals.time_resids.value)
                    toas_length = self._pulsar.toas.ntoas
                    logger.debug(
                        f"Residuals length: {residuals_length}, TOAs length: {toas_length}"
                    )

                    if residuals_length == toas_length:
                        # Filter residuals using the same mask as TOAs
                        from pylk.core.models.mock_pulsar import MockResiduals

                        # Get residuals in microseconds, filter, then convert back to seconds for MockResiduals
                        filtered_residuals_us = self._pulsar.residuals.time_resids.value[keep_mask]
                        filtered_residuals_s = (
                            filtered_residuals_us / 1e6
                        )  # Convert back to seconds

                        # Create new MockResiduals with filtered data
                        new_residuals = MockResiduals(self._pulsar.toas, self._pulsar.model)
                        new_residuals.time_resids = (
                            filtered_residuals_s * new_residuals.time_resids.unit
                        )
                        self._pulsar.residuals = new_residuals
                        logger.debug(
                            f"Updated mock residuals: removed TOA at index {index}, converted us->s"
                        )
                    else:
                        logger.warning(
                            f"Length mismatch: residuals={residuals_length}, toas={toas_length}, skipping residual filtering"
                        )

            # Update TOAs to only include remaining ones
            # For MockPulsar, we need to create a new MockTOAs object with filtered data
            if self._par_path == "MOCK_PAR" and self._tim_path == "MOCK_TIM":
                # Create new MockTOAs with filtered data
                from pylk.core.models.mock_pulsar import MockTOAs

                filtered_mjds = self._pulsar.toas.get_mjds().value[keep_mask]
                filtered_errors = self._pulsar.toas.get_errors().value[keep_mask]
                self._pulsar.toas = MockTOAs(
                    n_toas=len(filtered_mjds), complexity=self._pulsar.complexity
                )
                # Update the internal data
                self._pulsar.toas._mjds = filtered_mjds * self._pulsar.toas._mjds.unit
                self._pulsar.toas._errors = filtered_errors * self._pulsar.toas._errors.unit
            else:
                # For PINT, use normal subscripting
                self._pulsar.toas = self._pulsar.toas[keep_mask]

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
