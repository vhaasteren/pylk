"""Fitting controls and options widgets."""

from __future__ import annotations

import logging
from typing import Any

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

logger = logging.getLogger(__name__)


class PlkActionsWidget(QWidget):
    """Widget with fitting action buttons (Qt6 equivalent of qtip's PlkActionsWidget)."""

    # Signals
    fitRequested = pyqtSignal()
    refitRequested = pyqtSignal()
    revertRequested = pyqtSignal()
    resetRequested = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        """Initialize the actions widget.

        Args:
            parent: Optional parent widget
        """
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI with fitting action buttons."""
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Fit button
        self._fit_button = QPushButton("Fit")
        self._fit_button.setToolTip("Fit the selected parameters to the current model")
        self._fit_button.clicked.connect(self.fitRequested.emit)
        layout.addWidget(self._fit_button)

        # Re-fit button
        self._refit_button = QPushButton("Re-fit")
        self._refit_button.setToolTip("Re-fit using the current parameter selection")
        self._refit_button.clicked.connect(self.refitRequested.emit)
        self._refit_button.setEnabled(False)  # Disabled until first fit
        layout.addWidget(self._refit_button)

        # Revert button
        self._revert_button = QPushButton("Revert")
        self._revert_button.setToolTip("Undo the last model fit")
        self._revert_button.clicked.connect(self.revertRequested.emit)
        self._revert_button.setEnabled(False)  # Disabled until first fit
        layout.addWidget(self._revert_button)

        # Reset button
        self._reset_button = QPushButton("Reset")
        self._reset_button.setToolTip("Reset everything to the beginning of the session")
        self._reset_button.clicked.connect(self.resetRequested.emit)
        layout.addWidget(self._reset_button)

        # Add stretch to push buttons to the left
        layout.addStretch()

        self.setLayout(layout)

    def set_fit_state(self, has_been_fitted: bool) -> None:
        """Update button states based on fitting status.

        Args:
            has_been_fitted: Whether a fit has been performed
        """
        self._refit_button.setEnabled(has_been_fitted)
        self._revert_button.setEnabled(has_been_fitted)

        # Update button text
        if has_been_fitted:
            self._fit_button.setText("Re-fit")
        else:
            self._fit_button.setText("Fit")

    def set_fitting_in_progress(self, in_progress: bool) -> None:
        """Update button states during fitting operations.

        Args:
            in_progress: Whether fitting is currently in progress
        """
        self._fit_button.setEnabled(not in_progress)
        self._refit_button.setEnabled(not in_progress and self._refit_button.isEnabled())
        self._revert_button.setEnabled(not in_progress and self._revert_button.isEnabled())
        self._reset_button.setEnabled(not in_progress)


class PlkFittingOptionsWidget(QWidget):
    """Widget for configuring fitting behavior and options."""

    # Signals
    fitterChanged = pyqtSignal(str)  # fitter_name
    subtractMeanChanged = pyqtSignal(bool)  # subtract_mean
    randomModelsChanged = pyqtSignal(bool)  # random_models
    iterationsChanged = pyqtSignal(int)  # iterations
    logLevelChanged = pyqtSignal(str)  # log_level
    optionsChanged = pyqtSignal(dict)  # all options changed

    def __init__(self, parent: QWidget | None = None) -> None:
        """Initialize the fitting options widget.

        Args:
            parent: Optional parent widget
        """
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI with fitting options."""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Fitter selection
        fitter_layout = QHBoxLayout()
        fitter_layout.addWidget(QLabel("Fitter:"))

        self._fitter_combo = QComboBox()
        self._fitter_combo.addItems(
            [
                "GLSFitter",
                "WLSFitter",
                "DownhillWLSFitter",
                "DownhillGLSFitter",
                "WidebandTOAFitter",
                "WidebandDownhillFitter",
                "WidebandLMFitter",
            ]
        )
        self._fitter_combo.setCurrentText("GLSFitter")
        self._fitter_combo.currentTextChanged.connect(self._on_fitter_changed)
        fitter_layout.addWidget(self._fitter_combo)
        fitter_layout.addStretch()

        layout.addLayout(fitter_layout)

        # Fitting options
        options_layout = QVBoxLayout()

        # Subtract mean checkbox
        self._subtract_mean_checkbox = QCheckBox("Subtract Mean")
        self._subtract_mean_checkbox.setToolTip("Subtract mean from residuals before fitting")
        self._subtract_mean_checkbox.stateChanged.connect(
            lambda checked: self._on_subtract_mean_changed(checked > 0)
        )
        options_layout.addWidget(self._subtract_mean_checkbox)

        # Random models checkbox
        self._random_models_checkbox = QCheckBox("Random Models")
        self._random_models_checkbox.setToolTip("Use random models for fitting")
        self._random_models_checkbox.stateChanged.connect(
            lambda checked: self._on_random_models_changed(checked > 0)
        )
        options_layout.addWidget(self._random_models_checkbox)

        layout.addLayout(options_layout)

        # Advanced options
        advanced_layout = QHBoxLayout()

        # Iterations
        advanced_layout.addWidget(QLabel("Iterations:"))
        self._iterations_spinbox = QSpinBox()
        self._iterations_spinbox.setMinimum(1)
        self._iterations_spinbox.setMaximum(100)
        self._iterations_spinbox.setValue(4)
        self._iterations_spinbox.valueChanged.connect(self._on_iterations_changed)
        advanced_layout.addWidget(self._iterations_spinbox)

        # Log level
        advanced_layout.addWidget(QLabel("Log Level:"))
        self._log_level_combo = QComboBox()
        self._log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        self._log_level_combo.setCurrentText("INFO")
        self._log_level_combo.currentTextChanged.connect(self._on_log_level_changed)
        advanced_layout.addWidget(self._log_level_combo)

        advanced_layout.addStretch()
        layout.addLayout(advanced_layout)

        self.setLayout(layout)

    def get_fitting_options(self) -> dict[str, Any]:
        """Get current fitting options.

        Returns:
            Dictionary of fitting options
        """
        return {
            "fitter": self._fitter_combo.currentText(),
            "subtract_mean": self._subtract_mean_checkbox.isChecked(),
            "random_models": self._random_models_checkbox.isChecked(),
            "iterations": self._iterations_spinbox.value(),
            "log_level": self._log_level_combo.currentText(),
        }

    def set_fitting_options(self, options: dict[str, Any]) -> None:
        """Set fitting options.

        Args:
            options: Dictionary of fitting options
        """
        if "fitter" in options:
            self._fitter_combo.setCurrentText(options["fitter"])
        if "subtract_mean" in options:
            self._subtract_mean_checkbox.setChecked(options["subtract_mean"])
        if "random_models" in options:
            self._random_models_checkbox.setChecked(options["random_models"])
        if "iterations" in options:
            self._iterations_spinbox.setValue(options["iterations"])
        if "log_level" in options:
            self._log_level_combo.setCurrentText(options["log_level"])

    def _on_fitter_changed(self, fitter_name: str) -> None:
        """Handle fitter selection change.

        Args:
            fitter_name: Name of the selected fitter
        """
        logger.debug(f"Fitter changed to: {fitter_name}")
        self.fitterChanged.emit(fitter_name)
        self._on_option_changed()

    def _on_subtract_mean_changed(self, enabled: bool) -> None:
        """Handle subtract mean checkbox change.

        Args:
            enabled: Whether subtract mean is enabled
        """
        logger.debug(f"Subtract mean {'enabled' if enabled else 'disabled'}")
        self.subtractMeanChanged.emit(enabled)
        self._on_option_changed()

    def _on_random_models_changed(self, enabled: bool) -> None:
        """Handle random models checkbox change.

        Args:
            enabled: Whether random models is enabled
        """
        logger.debug(f"Random models {'enabled' if enabled else 'disabled'}")
        self.randomModelsChanged.emit(enabled)
        self._on_option_changed()

    def _on_iterations_changed(self, iterations: int) -> None:
        """Handle iterations spinbox change.

        Args:
            iterations: Number of iterations
        """
        logger.debug(f"Iterations changed to: {iterations}")
        self.iterationsChanged.emit(iterations)
        self._on_option_changed()

    def _on_log_level_changed(self, log_level: str) -> None:
        """Handle log level combo change.

        Args:
            log_level: Selected log level
        """
        logger.debug(f"Log level changed to: {log_level}")
        self.logLevelChanged.emit(log_level)
        self._on_option_changed()

    def _on_option_changed(self) -> None:
        """Handle any option change."""
        options = self.get_fitting_options()
        logger.debug(f"Fitting options changed: {options}")
        self.optionsChanged.emit(options)
