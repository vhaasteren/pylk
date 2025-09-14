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

        # Add tabs
        self._tab_widget.addTab(self._parameter_widget, "Parameters")
        self._tab_widget.addTab(self._actions_widget, "Fitting")
        self._tab_widget.addTab(self._stats_widget, "Results")

        self.setLayout(layout)

    def _create_widgets(self) -> None:
        """Create all child widgets."""
        # Parameter selection widget
        self._parameter_widget = PlkFitBoxesWidget()
        self._parameter_widget.parameterChanged.connect(self.parameterChanged.emit)
        self._parameter_widget.componentChanged.connect(self.componentChanged.emit)

        # Actions widget
        self._actions_widget = PlkActionsWidget()
        self._actions_widget.fitRequested.connect(self.fitRequested.emit)
        self._actions_widget.refitRequested.connect(self.refitRequested.emit)
        self._actions_widget.revertRequested.connect(self.revertRequested.emit)
        self._actions_widget.resetRequested.connect(self.resetRequested.emit)

        # Options widget
        self._options_widget = PlkFittingOptionsWidget()
        self._options_widget.fitterChanged.connect(self.fitterChanged.emit)
        self._options_widget.subtractMeanChanged.connect(self.subtractMeanChanged.emit)
        self._options_widget.randomModelsChanged.connect(self.randomModelsChanged.emit)
        self._options_widget.iterationsChanged.connect(self.iterationsChanged.emit)
        self._options_widget.logLevelChanged.connect(self.logLevelChanged.emit)

        # Stats widget
        self._stats_widget = PlkFitStatsWidget()
        self._stats_widget.residualModeChanged.connect(self.residualModeChanged.emit)

        # Add options widget to actions tab
        actions_layout = self._actions_widget.layout()
        if actions_layout:
            # Create a container for actions and options
            from PyQt6.QtWidgets import QVBoxLayout, QWidget

            container = QWidget()
            container_layout = QVBoxLayout()
            container_layout.addWidget(self._actions_widget)
            container_layout.addWidget(self._options_widget)
            container.setLayout(container_layout)

            # Replace the actions tab content
            self._tab_widget.removeTab(1)  # Remove the old actions tab
            self._tab_widget.insertTab(1, container, "Fitting")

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
