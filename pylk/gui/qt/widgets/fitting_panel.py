"""Main fitting panel that integrates all fitting widgets."""

from __future__ import annotations

import logging
from typing import Any

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from .fit_stats_widget import PlkFitStatsWidget
from .fitting_controls_widget import PlkActionsWidget, PlkFittingOptionsWidget
from .parameter_selection_widget import PlkFitBoxesWidget

logger = logging.getLogger(__name__)


class PlkFittingPanel(QWidget):
    """Main container widget with QTabWidget for all fitting-related widgets."""

    # Signals - Forward signals from child widgets
    parameterChanged = pyqtSignal(str, bool)  # parameter_name, is_checked
    componentChanged = pyqtSignal(str, bool)  # component_name, is_checked
    fitRequested = pyqtSignal()
    refitRequested = pyqtSignal()
    revertRequested = pyqtSignal()
    resetRequested = pyqtSignal()
    fitterChanged = pyqtSignal(str)  # fitter_name
    subtractMeanChanged = pyqtSignal(bool)  # subtract_mean
    randomModelsChanged = pyqtSignal(bool)  # random_models
    iterationsChanged = pyqtSignal(int)  # iterations
    logLevelChanged = pyqtSignal(str)  # log_level
    residualModeChanged = pyqtSignal(str)  # "pre-fit" or "post-fit"

    def __init__(self, parent: QWidget | None = None) -> None:
        """Initialize the fitting panel.

        Args:
            parent: Optional parent widget
        """
        super().__init__(parent)
        self._parameter_widget = None
        self._actions_widget = None
        self._options_widget = None
        self._stats_widget = None
        self._tab_widget = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI with tabbed interface."""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Create tab widget
        self._tab_widget = QTabWidget()
        layout.addWidget(self._tab_widget)

        # Create child widgets
        self._create_widgets()

        # Create container for actions and options
        fitting_container = QWidget()
        fitting_layout = QVBoxLayout()
        fitting_layout.addWidget(self._actions_widget)
        fitting_layout.addWidget(self._options_widget)
        fitting_container.setLayout(fitting_layout)

        # Add tabs
        self._tab_widget.addTab(self._parameter_widget, "Parameters")
        self._tab_widget.addTab(fitting_container, "Fitting")
        self._tab_widget.addTab(self._stats_widget, "Results")

        self.setLayout(layout)

    def _create_widgets(self) -> None:
        """Create all child widgets."""
        logger.debug("Creating fitting panel child widgets")

        # Parameter selection widget
        self._parameter_widget = PlkFitBoxesWidget()
        self._parameter_widget.parameterChanged.connect(self._on_parameter_changed)
        self._parameter_widget.componentChanged.connect(self._on_component_changed)
        logger.debug("Created parameter selection widget")

        # Actions widget
        self._actions_widget = PlkActionsWidget()
        self._actions_widget.fitRequested.connect(self._on_fit_requested)
        self._actions_widget.refitRequested.connect(self._on_refit_requested)
        self._actions_widget.revertRequested.connect(self._on_revert_requested)
        self._actions_widget.resetRequested.connect(self._on_reset_requested)
        logger.debug("Created actions widget")

        # Options widget
        self._options_widget = PlkFittingOptionsWidget()
        self._options_widget.fitterChanged.connect(self._on_fitter_changed)
        self._options_widget.subtractMeanChanged.connect(self._on_subtract_mean_changed)
        self._options_widget.randomModelsChanged.connect(self._on_random_models_changed)
        self._options_widget.iterationsChanged.connect(self._on_iterations_changed)
        self._options_widget.logLevelChanged.connect(self._on_log_level_changed)
        logger.debug("Created options widget")

        # Stats widget
        self._stats_widget = PlkFitStatsWidget()
        self._stats_widget.residualModeChanged.connect(self._on_residual_mode_changed)
        logger.debug("Created stats widget")

        logger.debug("Created all fitting panel widgets")

    def set_model(self, model: Any) -> None:
        """Set the PINT model for the parameter selection widget.

        Args:
            model: PINT timing model
        """
        if self._parameter_widget:
            self._parameter_widget.set_model(model)
            logger.debug("Set model for parameter selection widget")

    def get_selected_parameters(self) -> list[str]:
        """Get list of currently selected parameters.

        Returns:
            List of selected parameter names
        """
        if self._parameter_widget:
            return self._parameter_widget.get_selected_parameters()
        return []

    def get_fitting_options(self) -> dict[str, Any]:
        """Get current fitting options.

        Returns:
            Dictionary of fitting options
        """
        if self._options_widget:
            return self._options_widget.get_fitting_options()
        return {}

    def set_fitting_options(self, options: dict[str, Any]) -> None:
        """Set fitting options.

        Args:
            options: Dictionary of fitting options
        """
        if self._options_widget:
            self._options_widget.set_fitting_options(options)

    def set_fit_state(self, has_been_fitted: bool) -> None:
        """Update button states based on fitting status.

        Args:
            has_been_fitted: Whether a fit has been performed
        """
        if self._actions_widget:
            self._actions_widget.set_fit_state(has_been_fitted)

    def set_fitting_in_progress(self, in_progress: bool) -> None:
        """Update button states during fitting operations.

        Args:
            in_progress: Whether fitting is currently in progress
        """
        if self._actions_widget:
            self._actions_widget.set_fitting_in_progress(in_progress)

    def update_fit_statistics(self, stats: dict[str, Any]) -> None:
        """Update the displayed fit statistics.

        Args:
            stats: Dictionary containing fit statistics
        """
        if self._stats_widget:
            self._stats_widget.update_fit_statistics(stats)

    def update_parameter_changes(self, changes: dict[str, Any]) -> None:
        """Update the displayed parameter changes.

        Args:
            changes: Dictionary containing parameter changes
        """
        if self._stats_widget:
            self._stats_widget.update_parameter_changes(changes)

    def update_fit_status(self, status: str, is_error: bool = False) -> None:
        """Update the fit status display.

        Args:
            status: Status message
            is_error: Whether this is an error status
        """
        if self._stats_widget:
            self._stats_widget.update_fit_status(status, is_error)

    def clear_statistics(self) -> None:
        """Clear all displayed statistics."""
        if self._stats_widget:
            self._stats_widget.clear_statistics()

    def get_residual_mode(self) -> str:
        """Get the current residual mode.

        Returns:
            "pre-fit" or "post-fit"
        """
        if self._stats_widget:
            return self._stats_widget.get_residual_mode()
        return "pre-fit"

    def set_residual_mode(self, mode: str) -> None:
        """Set the residual mode.

        Args:
            mode: "pre-fit" or "post-fit"
        """
        if self._stats_widget:
            self._stats_widget.set_residual_mode(mode)

    def _on_parameter_changed(self, parameter_name: str, is_checked: bool) -> None:
        """Handle parameter changed signal from parameter widget.

        Args:
            parameter_name: Name of the parameter that changed
            is_checked: Whether the parameter is now checked
        """
        logger.debug(f"Parameter changed: {parameter_name} = {is_checked}")
        self.parameterChanged.emit(parameter_name, is_checked)

    def _on_component_changed(self, component_name: str, is_checked: bool) -> None:
        """Handle component changed signal from parameter widget.

        Args:
            component_name: Name of the component that changed
            is_checked: Whether the component is now checked
        """
        logger.debug(f"Component changed: {component_name} = {is_checked}")
        self.componentChanged.emit(component_name, is_checked)

    def _on_fit_requested(self) -> None:
        """Handle fit requested signal from actions widget."""
        logger.debug("Fit requested from actions widget")
        self.fitRequested.emit()

    def _on_refit_requested(self) -> None:
        """Handle re-fit requested signal from actions widget."""
        logger.debug("Re-fit requested from actions widget")
        self.refitRequested.emit()

    def _on_revert_requested(self) -> None:
        """Handle revert requested signal from actions widget."""
        logger.debug("Revert requested from actions widget")
        self.revertRequested.emit()

    def _on_reset_requested(self) -> None:
        """Handle reset requested signal from actions widget."""
        logger.debug("Reset requested from actions widget")
        self.resetRequested.emit()

    def _on_fitter_changed(self, fitter_name: str) -> None:
        """Handle fitter changed signal from options widget.

        Args:
            fitter_name: Name of the selected fitter
        """
        logger.debug(f"Fitter changed: {fitter_name}")
        self.fitterChanged.emit(fitter_name)

    def _on_subtract_mean_changed(self, subtract_mean: bool) -> None:
        """Handle subtract mean changed signal from options widget.

        Args:
            subtract_mean: Whether to subtract mean
        """
        logger.debug(f"Subtract mean changed: {subtract_mean}")
        self.subtractMeanChanged.emit(subtract_mean)

    def _on_random_models_changed(self, random_models: bool) -> None:
        """Handle random models changed signal from options widget.

        Args:
            random_models: Whether to use random models
        """
        logger.debug(f"Random models changed: {random_models}")
        self.randomModelsChanged.emit(random_models)

    def _on_iterations_changed(self, iterations: int) -> None:
        """Handle iterations changed signal from options widget.

        Args:
            iterations: Number of iterations
        """
        logger.debug(f"Iterations changed: {iterations}")
        self.iterationsChanged.emit(iterations)

    def _on_log_level_changed(self, log_level: str) -> None:
        """Handle log level changed signal from options widget.

        Args:
            log_level: Log level string
        """
        logger.debug(f"Log level changed: {log_level}")
        self.logLevelChanged.emit(log_level)

    def _on_residual_mode_changed(self, mode: str) -> None:
        """Handle residual mode changed signal from stats widget.

        Args:
            mode: Residual mode ("pre-fit" or "post-fit")
        """
        logger.debug(f"Residual mode changed: {mode}")
        self.residualModeChanged.emit(mode)
