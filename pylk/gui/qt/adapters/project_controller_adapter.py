"""Qt adapter for core ProjectController."""

from __future__ import annotations

from qtpy.QtCore import QObject, Signal

from pylk.core.controllers.project import ProjectController
from pylk.gui.qt.adapters.pulsar_model_adapter import QtPulsarModelAdapter
from pylk.gui.qt.adapters.signal_adapter import QtSignalAdapter


class QtProjectControllerAdapter(QObject):
    """Qt adapter for core ProjectController that provides Qt signals."""

    # Qt signals
    projectLoaded = Signal(object)  # QtPulsarModelAdapter
    projectClosed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        """Initialize the Qt ProjectController adapter."""
        super().__init__(parent)
        self._signal_adapter = QtSignalAdapter(self)
        self._core_controller = ProjectController(self._signal_adapter)
        self._connect_signals()

    @property
    def core_controller(self) -> ProjectController:
        """Get the underlying core controller."""
        return self._core_controller

    @property
    def model(self) -> QtPulsarModelAdapter | None:
        """The current pulsar model adapter."""
        core_model = self._core_controller.model
        if core_model is None:
            return None

        # Return the Qt adapter that wraps this core model
        return QtPulsarModelAdapter(self)

    @property
    def is_project_open(self) -> bool:
        """True if a project is currently open."""
        return self._core_controller.is_project_open()

    def open_project(
        self, par_path: str, tim_path: str, fitter: str = "auto", ephem: str | None = None
    ) -> QtPulsarModelAdapter:
        """Open a project with PAR and TIM files.

        Args:
            par_path: Path to PAR file
            tim_path: Path to TIM file
            fitter: Fitter type (default: "auto")
            ephem: Ephemeris to use (default: None for PINT default)

        Returns:
            The loaded QtPulsarModelAdapter

        Raises:
            ImportError: If PINT is not available
            Exception: If loading fails
        """
        # Use core controller to load the project
        core_model = self._core_controller.open_project(par_path, tim_path, fitter, ephem)

        # Create Qt adapter for the loaded model
        qt_model = QtPulsarModelAdapter(self)
        # Copy the core model data to the Qt adapter
        qt_model._core_model = core_model

        return qt_model

    def open_mock_project(self) -> QtPulsarModelAdapter:
        """Open a mock project with synthetic data for testing.

        Returns:
            The loaded QtPulsarModelAdapter with mock data

        Raises:
            Exception: If loading fails
        """
        # Use core controller to load the mock project
        core_model = self._core_controller.open_mock_project()

        # Create Qt adapter for the loaded model
        qt_model = QtPulsarModelAdapter(self)
        # Copy the core model data to the Qt adapter
        qt_model._core_model = core_model

        return qt_model

    def close_project(self) -> None:
        """Close the current project."""
        self._core_controller.close_project()

    def _connect_signals(self) -> None:
        """Connect core controller signals to Qt signals."""
        self._signal_adapter.connect("projectLoaded", self._on_project_loaded)
        self._signal_adapter.connect("projectClosed", self.projectClosed.emit)

    def _on_project_loaded(self, core_model: object) -> None:
        """Handle project loaded signal from core controller."""
        # Create Qt adapter for the loaded model
        qt_model = QtPulsarModelAdapter(self)
        qt_model._core_model = core_model
        self.projectLoaded.emit(qt_model)
