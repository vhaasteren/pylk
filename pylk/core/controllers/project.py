"""Core project controller for managing pulsar data (GUI-agnostic)."""

from __future__ import annotations

from typing import Any

from PyQt6.QtCore import QObject, pyqtSignal

from ..models.pulsar import PulsarModel


class ProjectController(QObject):
    """Core controller for managing project state and coordinating model/view (GUI-agnostic)."""

    # Qt signals
    projectLoaded = pyqtSignal(object)  # PulsarModel
    projectClosed = pyqtSignal()  # Project closed

    # Fitting operation signals
    fitStarted = pyqtSignal()  # Fitting operation started
    fitCompleted = pyqtSignal(dict)  # Fitting completed with results
    fitFailed = pyqtSignal(str)  # Fitting failed with error message
    fitProgress = pyqtSignal(str)  # Fitting progress updates
    parametersChanged = pyqtSignal(dict)  # Parameter changes
    statisticsUpdated = pyqtSignal(dict)  # Fit statistics updated

    def __init__(self, parent: QObject | None = None, default_backend: str = "pint") -> None:
        """Initialize the project controller.

        Args:
            parent: Optional parent QObject
            default_backend: Default backend type to use
        """
        super().__init__(parent)
        self._model: PulsarModel | None = None
        self._default_backend = default_backend

    @property
    def model(self) -> PulsarModel | None:
        """The current pulsar model."""
        return self._model

    @property
    def current_backend(self) -> str:
        """The current backend type."""
        return self._model.backend_type if self._model else self._default_backend

    def is_active(self) -> bool:
        """Check if the controller is active."""
        return self._model is not None and self._model.is_loaded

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

        # Create new model with default backend
        self._model = PulsarModel(self, backend=self._default_backend)

        # Load the project
        self._model.load(par_path, tim_path, fitter, ephem)

        # Emit Qt signal
        self.projectLoaded.emit(self._model)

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

        # Create new model with mock backend
        self._model = PulsarModel(self, backend="mock")

        # Load mock data
        self._model.load_mock_data()

        # Emit Qt signal
        self.projectLoaded.emit(self._model)

        return self._model

    def close_project(self) -> None:
        """Close the current project."""
        if self._model:
            self._model.clear()
            self._model = None
            # Emit Qt signal
            self.projectClosed.emit()

    def perform_fit(self, selected_parameters: list[str], fitting_options: dict[str, Any]) -> None:
        """Perform fitting operation with selected parameters and options.

        Args:
            selected_parameters: List of parameter names to fit
            fitting_options: Dictionary of fitting options
        """
        if not self.is_active():
            self.fitFailed.emit("No active project to fit")
            return

        try:
            self.fitStarted.emit()
            self.fitProgress.emit("Starting fit...")

            # TODO: Implement actual PINT fitting logic
            # For now, simulate fitting process
            self.fitProgress.emit("Fitting parameters...")

            # Simulate parameter changes
            param_changes = {param: {"old": 0.0, "new": 1.0} for param in selected_parameters}
            self.parametersChanged.emit(param_changes)

            # Simulate statistics update
            stats = {
                "chi2": 1234.56,
                "rms": 0.123,
                "dof": 100,
                "reduced_chi2": 12.35,
                "ntoa": 150,
                "npar": len(selected_parameters),
            }
            self.statisticsUpdated.emit(stats)

            self.fitProgress.emit("Fit completed successfully")
            self.fitCompleted.emit(
                {"parameters": param_changes, "statistics": stats, "success": True}
            )

        except Exception as e:
            self.fitFailed.emit(f"Fitting failed: {str(e)}")

    def perform_refit(self) -> None:
        """Perform re-fitting with current parameters."""
        if not self.is_active():
            self.fitFailed.emit("No active project to re-fit")
            return

        try:
            self.fitStarted.emit()
            self.fitProgress.emit("Starting re-fit...")

            # TODO: Implement actual PINT re-fitting logic
            self.fitProgress.emit("Re-fitting with current parameters...")

            # Simulate re-fit completion
            stats = {
                "chi2": 1200.00,
                "rms": 0.115,
                "dof": 100,
                "reduced_chi2": 12.00,
                "ntoa": 150,
                "npar": 5,
            }
            self.statisticsUpdated.emit(stats)

            self.fitProgress.emit("Re-fit completed successfully")
            self.fitCompleted.emit({"statistics": stats, "success": True})

        except Exception as e:
            self.fitFailed.emit(f"Re-fitting failed: {str(e)}")

    def revert_fit(self) -> None:
        """Revert to pre-fit state."""
        if not self.is_active():
            self.fitFailed.emit("No active project to revert")
            return

        try:
            self.fitProgress.emit("Reverting to pre-fit state...")

            # TODO: Implement actual PINT revert logic
            # Simulate revert completion
            self.fitProgress.emit("Reverted to pre-fit state")
            self.fitCompleted.emit({"reverted": True, "success": True})

        except Exception as e:
            self.fitFailed.emit(f"Revert failed: {str(e)}")

    def reset_fit(self) -> None:
        """Reset fitting state."""
        if not self.is_active():
            self.fitFailed.emit("No active project to reset")
            return

        try:
            self.fitProgress.emit("Resetting fitting state...")

            # TODO: Implement actual PINT reset logic
            # Simulate reset completion
            self.fitProgress.emit("Fitting state reset")
            self.fitCompleted.emit({"reset": True, "success": True})

        except Exception as e:
            self.fitFailed.emit(f"Reset failed: {str(e)}")

    def reset(self) -> None:
        """Reset the controller to initial state."""
        self.close_project()
