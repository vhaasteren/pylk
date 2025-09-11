"""Core pulsar data model using PINT (GUI-agnostic)."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

import numpy as np

from ..interfaces.model_interface import ModelInterface
from ..interfaces.signal_interface import SignalInterface
from ..mocks import generate_mock_pulsar_data

logger = logging.getLogger(__name__)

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


class PulsarModel(ModelInterface):
    """Core model for pulsar data loaded from PAR+TIM files (GUI-agnostic)."""

    def __init__(self, signal_handler: SignalInterface | None = None) -> None:
        """Initialize the pulsar model.

        Args:
            signal_handler: Optional signal handler for emitting events
        """
        self._signal_handler = signal_handler
        print(f"DEBUG: PulsarModel.__init__ - signal_handler: {type(signal_handler)}")
        self._model: Any = None
        self._toas: Any = None
        self._residuals: Any = None
        self._par_path: str | None = None
        self._tim_path: str | None = None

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

    def is_loaded(self) -> bool:
        """True if both PAR and TIM files are loaded."""
        return self._model is not None and self._toas is not None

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

            # Initialize selection mask
            self._selected_mask = np.zeros(len(self._toas), dtype=bool)
            logger.debug(f"Initialized selection mask for {len(self._toas)} TOAs")

            # Emit signals if signal handler is available
            if self._signal_handler:
                self._signal_handler.emit("modelChanged")
                self._signal_handler.emit("toasChanged")
                self._signal_handler.emit("selectionChanged", self._selected_mask)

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

            # Emit signals if signal handler is available
            if self._signal_handler:
                self._signal_handler.emit("modelChanged")
                self._signal_handler.emit("toasChanged")
                self._signal_handler.emit("selectionChanged", self._selected_mask)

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
        if not self.is_loaded():
            logger.warning("No model or TOAs loaded")
            return {}

        try:
            # Check if we're using mock data
            if self._par_path == "MOCK_PAR" and self._tim_path == "MOCK_TIM":
                # For mock data, residuals are already computed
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

            # Emit signal if signal handler is available
            if self._signal_handler:
                self._signal_handler.emit("residualsChanged", payload)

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
        if self._selected_mask is None and self.is_loaded():
            self._selected_mask = np.zeros(len(self._toas), dtype=bool)
        return self._selected_mask if self._selected_mask is not None else np.array([], dtype=bool)

    @property
    def selected_toas(self) -> Any:
        """PINT TOAs object for selected TOAs."""
        if (
            not self.is_loaded()
            or not hasattr(self, "_selected_mask")
            or self._selected_mask is None
        ):
            return None
        return self._toas[self._selected_mask] if np.any(self._selected_mask) else None

    def set_selection(self, mask: np.ndarray) -> None:
        """Set the selection mask for TOAs."""
        if not self.is_loaded():
            logger.warning("No TOAs loaded, cannot set selection")
            return

        if len(mask) != len(self._toas):
            logger.error(
                f"Selection mask length {len(mask)} does not match TOAs length {len(self._toas)}"
            )
            return

        self._selected_mask = mask.astype(bool)
        if self._signal_handler:
            self._signal_handler.emit("selectionChanged", self._selected_mask)
        logger.debug(f"Selection updated: {np.sum(self._selected_mask)} TOAs selected")

    def toggle_selection(self, index: int) -> None:
        """Toggle selection of a single TOA."""
        if not self.is_loaded():
            logger.warning("No TOAs loaded, cannot toggle selection")
            return

        if index < 0 or index >= len(self._toas):
            logger.error(f"TOA index {index} out of range [0, {len(self._toas)-1}]")
            return

        # Ensure selection mask is initialized
        if not hasattr(self, "_selected_mask") or self._selected_mask is None:
            self._selected_mask = np.zeros(len(self._toas), dtype=bool)

        self._selected_mask[index] = not self._selected_mask[index]
        print(
            f"DEBUG: Toggled TOA {index}, now {'selected' if self._selected_mask[index] else 'deselected'}"
        )
        if self._signal_handler:
            print(
                f"DEBUG: Core model emitting selectionChanged signal with {np.sum(self._selected_mask)} selected TOAs"
            )
            print(f"DEBUG: Core model signal_handler type: {type(self._signal_handler)}")
            self._signal_handler.emit("selectionChanged", self._selected_mask)
            print("DEBUG: Core model signal emission completed")
        else:
            print("DEBUG: Core model - No signal handler available")
        logger.debug(f"TOA {index} {'selected' if self._selected_mask[index] else 'deselected'}")

    def clear_selection(self) -> None:
        """Clear all TOA selections."""
        if hasattr(self, "_selected_mask") and self._selected_mask is not None:
            self._selected_mask.fill(False)
            if self._signal_handler:
                self._signal_handler.emit("selectionChanged", self._selected_mask)
            logger.debug("All TOA selections cleared")

    def select_area(self, x_min: float, x_max: float, y_min: float, y_max: float) -> None:
        """Select TOAs within a rectangular area."""
        if not self.is_loaded():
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
        if self._signal_handler:
            print(
                f"DEBUG: Core model area selection emitting signal with {np.sum(self._selected_mask)} selected TOAs"
            )
            self._signal_handler.emit("selectionChanged", self._selected_mask)
            print("DEBUG: Core model area selection signal emission completed")
        else:
            print("DEBUG: Core model area selection - No signal handler available")
        logger.debug(f"Area selection: {np.sum(in_area)} TOAs added to selection")

    def delete_selected_toas(self) -> None:
        """Delete all selected TOAs from the dataset."""
        if (
            not self.is_loaded()
            or not hasattr(self, "_selected_mask")
            or self._selected_mask is None
        ):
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
            print(f"DEBUG: Deleting {len(selected_indices)} TOAs, recomputing residuals...")
            residuals_payload = self.compute_prefit_residuals()
            print(
                f"DEBUG: Residuals recomputed - MJD: {len(residuals_payload.get('mjd', []))}, Res: {len(residuals_payload.get('res', []))}"
            )

            # Verify data consistency
            mjd_len = len(residuals_payload.get("mjd", []))
            res_len = len(residuals_payload.get("res", []))
            if mjd_len != res_len:
                print(
                    f"DEBUG: ERROR - Data length mismatch after deletion: MJD={mjd_len}, Res={res_len}"
                )
                # This should not happen - investigate the issue

            # Emit signals
            if self._signal_handler:
                print("DEBUG: Emitting toasChanged and selectionChanged signals after deletion")
                self._signal_handler.emit("toasChanged")
                self._signal_handler.emit("selectionChanged", np.array([], dtype=bool))

            logger.info(f"Deleted {len(selected_indices)} TOAs")

        except Exception as e:
            logger.error(f"Failed to delete selected TOAs: {e}", exc_info=True)
