"""Core project controller for managing pulsar data (GUI-agnostic)."""

from __future__ import annotations

from typing import Any

from ..interfaces.controller_interface import ControllerInterface
from ..interfaces.signal_interface import SignalInterface
from ..models.pulsar import PulsarModel


class ProjectController(ControllerInterface):
    """Core controller for managing project state and coordinating model/view (GUI-agnostic)."""

    def __init__(self, signal_handler: SignalInterface | None = None) -> None:
        """Initialize the project controller.

        Args:
            signal_handler: Optional signal handler for emitting events
        """
        self._signal_handler = signal_handler
        self._model: PulsarModel | None = None

    @property
    def model(self) -> PulsarModel | None:
        """The current pulsar model."""
        return self._model

    def is_active(self) -> bool:
        """Check if the controller is active."""
        return self._model is not None and self._model.is_loaded()

    def is_project_open(self) -> bool:
        """True if a project is currently open."""
        return self.is_active()

    def get_state(self) -> dict[str, Any]:
        """Get the current controller state."""
        return {
            "model": self._model,
            "is_active": self.is_active(),
            "is_project_open": self.is_project_open(),
        }

    def open_project(
        self, par_path: str, tim_path: str, fitter: str = "auto", ephem: str | None = None
    ) -> PulsarModel:
        """Open a project with PAR and TIM files.

        Args:
            par_path: Path to PAR file
            tim_path: Path to TIM file
            fitter: Fitter type (default: "auto")
            ephem: Ephemeris to use (default: None for PINT default)

        Returns:
            The loaded PulsarModel

        Raises:
            ImportError: If PINT is not available
            Exception: If loading fails
        """
        # Close any existing project
        self.close_project()

        # Create new model with signal handler
        self._model = PulsarModel(self._signal_handler)

        # Load the project
        self._model.load(par_path, tim_path, fitter, ephem)

        # Emit signal if signal handler is available
        if self._signal_handler:
            self._signal_handler.emit("projectLoaded", self._model)

        return self._model

    def open_mock_project(self) -> PulsarModel:
        """Open a mock project with synthetic data for testing.

        Returns:
            The loaded PulsarModel with mock data

        Raises:
            Exception: If loading fails
        """
        # Close any existing project
        self.close_project()

        # Create new model with signal handler
        self._model = PulsarModel(self._signal_handler)

        # Load mock data
        self._model.load_mock_data()

        # Emit signal if signal handler is available
        if self._signal_handler:
            self._signal_handler.emit("projectLoaded", self._model)

        return self._model

    def close_project(self) -> None:
        """Close the current project."""
        if self._model:
            self._model.clear()
            self._model = None
            # Emit signal if signal handler is available
            if self._signal_handler:
                self._signal_handler.emit("projectClosed")

    def reset(self) -> None:
        """Reset the controller to initial state."""
        self.close_project()
