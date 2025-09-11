"""Qt adapter for core PulsarModel."""

from __future__ import annotations

from typing import Any

import numpy as np
from qtpy.QtCore import QObject, Signal

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.adapters.signal_adapter import QtSignalAdapter


class QtPulsarModelAdapter(QObject):
    """Qt adapter for core PulsarModel that provides Qt signals."""

    # Qt signals
    modelChanged = Signal()
    toasChanged = Signal()
    residualsChanged = Signal(dict)  # payload: {mjd, res, err, rms_us, n}
    selectionChanged = Signal(object)  # payload: boolean array of selected TOAs

    def __init__(self, parent: QObject | None = None) -> None:
        """Initialize the Qt PulsarModel adapter."""
        super().__init__(parent)
        self._signal_adapter = QtSignalAdapter(self)
        self._core_model = PulsarModel(self._signal_adapter)
        self._connect_signals()

    @property
    def core_model(self) -> PulsarModel:
        """Get the underlying core model."""
        return self._core_model

    @property
    def model(self) -> Any:
        """The loaded timing model."""
        return self._core_model.model

    @property
    def toas(self) -> Any:
        """The loaded TOAs."""
        return self._core_model.toas

    @property
    def residuals(self) -> Any:
        """The pre-fit residuals."""
        return self._core_model.residuals

    @property
    def par_path(self) -> str | None:
        """Path to the loaded PAR file."""
        return self._core_model.par_path

    @property
    def tim_path(self) -> str | None:
        """Path to the loaded TIM file."""
        return self._core_model.tim_path

    @property
    def is_loaded(self) -> bool:
        """True if both PAR and TIM files are loaded."""
        return self._core_model.is_loaded()

    def load(
        self, par_path: str, tim_path: str, fitter: str = "auto", ephem: str | None = None
    ) -> None:
        """Load PAR and TIM files using PINT."""
        self._core_model.load(par_path, tim_path, fitter, ephem)

    def compute_prefit_residuals(self) -> dict[str, Any]:
        """Compute pre-fit residuals and emit residualsChanged signal."""
        return self._core_model.compute_prefit_residuals()

    def clear(self) -> None:
        """Clear loaded data."""
        self._core_model.clear()

    def hash_model_params(self) -> str:
        """Compute hash of model parameters."""
        return self._core_model.hash_model_params()

    def hash_toas(self) -> str:
        """Compute hash of TOAs."""
        return self._core_model.hash_toas()

    def hash_residuals(self) -> str:
        """Compute hash of residuals."""
        return self._core_model.hash_residuals()

    # Selection methods
    @property
    def selected_mask(self):
        """Boolean array of selected TOAs."""
        return self._core_model.selected_mask

    @property
    def selected_toas(self):
        """PINT TOAs object for selected TOAs."""
        return self._core_model.selected_toas

    def set_selection(self, mask) -> None:
        """Set the selection mask for TOAs."""
        self._core_model.set_selection(mask)

    def toggle_selection(self, index: int) -> None:
        """Toggle selection of a single TOA."""
        self._core_model.toggle_selection(index)

    def clear_selection(self) -> None:
        """Clear all TOA selections."""
        self._core_model.clear_selection()

    def select_area(self, x_min: float, x_max: float, y_min: float, y_max: float) -> None:
        """Select TOAs within a rectangular area."""
        self._core_model.select_area(x_min, x_max, y_min, y_max)

    def delete_selected_toas(self) -> None:
        """Delete all selected TOAs from the dataset."""
        self._core_model.delete_selected_toas()

    def _connect_signals(self) -> None:
        """Connect core model signals to Qt signals."""
        print("DEBUG: _connect_signals called")
        self._signal_adapter.connect("modelChanged", self.modelChanged.emit)
        self._signal_adapter.connect("toasChanged", self.toasChanged.emit)
        self._signal_adapter.connect("residualsChanged", self.residualsChanged.emit)
        print("DEBUG: Connecting selectionChanged signal through SignalAdapter")
        # Connect through SignalAdapter - this should now work with the fixed emit method
        self._signal_adapter.connect("selectionChanged", self._on_selection_changed_adapter)
        print("DEBUG: SignalAdapter connection established")
        print("DEBUG: _connect_signals completed")

    def _on_selection_changed_adapter(self, selected_mask) -> None:
        """Adapter method to handle selection changes and emit Qt signal."""
        print("DEBUG: Qt Adapter _on_selection_changed_adapter called")
        if isinstance(selected_mask, np.ndarray):
            print(
                f"DEBUG: Qt Adapter received selectionChanged signal with {np.sum(selected_mask)} selected TOAs"
            )
        else:
            print(
                f"DEBUG: Qt Adapter received selectionChanged signal with non-array data: {type(selected_mask)}"
            )
        print(f"DEBUG: Qt Adapter signal type: {type(self.selectionChanged)}")
        print(
            f"DEBUG: Qt Adapter signal receivers: {len(self.selectionChanged.receivers()) if hasattr(self.selectionChanged, 'receivers') else 'unknown'}"
        )
        print("DEBUG: Qt Adapter emitting Qt selectionChanged signal")
        self.selectionChanged.emit(selected_mask)
        print("DEBUG: Qt Adapter Qt signal emitted")
        print("DEBUG: Qt Adapter - checking if GUI is connected to this signal")
        # Check if the GUI widget is connected to this signal
        if hasattr(self, "_gui_widget") and self._gui_widget:
            print("DEBUG: Qt Adapter - GUI widget exists, checking connection")
        else:
            print("DEBUG: Qt Adapter - No GUI widget reference available")
