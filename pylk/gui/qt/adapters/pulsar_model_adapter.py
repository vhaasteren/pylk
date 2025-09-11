"""Qt adapter for core PulsarModel."""

from __future__ import annotations

from typing import Any

from qtpy.QtCore import QObject, Signal

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.adapters.signal_adapter import QtSignalAdapter


class QtPulsarModelAdapter(QObject):
    """Qt adapter for core PulsarModel that provides Qt signals."""

    # Qt signals
    modelChanged = Signal()
    toasChanged = Signal()
    residualsChanged = Signal(dict)  # payload: {mjd, res, err, rms_us, n}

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

    def _connect_signals(self) -> None:
        """Connect core model signals to Qt signals."""
        self._signal_adapter.connect("modelChanged", self.modelChanged.emit)
        self._signal_adapter.connect("toasChanged", self.toasChanged.emit)
        self._signal_adapter.connect("residualsChanged", self.residualsChanged.emit)
