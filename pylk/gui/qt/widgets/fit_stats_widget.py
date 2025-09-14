"""Fit statistics and results display widgets."""

from __future__ import annotations

import logging
from typing import Any

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

logger = logging.getLogger(__name__)


class PlkResidualSwitchWidget(QWidget):
    """Widget for switching between pre-fit and post-fit residuals."""

    # Signals
    residualModeChanged = pyqtSignal(str)  # "pre-fit" or "post-fit"

    def __init__(self, parent: QWidget | None = None) -> None:
        """Initialize the residual switch widget.

        Args:
            parent: Optional parent widget
        """
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI with radio buttons for residual mode selection."""
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Button group for mutually exclusive selection
        self._button_group = QButtonGroup(self)

        # Pre-fit radio button
        self._prefit_radio = QRadioButton("Pre-fit")
        self._prefit_radio.setChecked(True)  # Default to pre-fit
        self._prefit_radio.toggled.connect(
            lambda checked: self._on_mode_changed("pre-fit") if checked else None
        )
        self._button_group.addButton(self._prefit_radio, 0)
        layout.addWidget(self._prefit_radio)

        # Post-fit radio button
        self._postfit_radio = QRadioButton("Post-fit")
        self._postfit_radio.toggled.connect(
            lambda checked: self._on_mode_changed("post-fit") if checked else None
        )
        self._button_group.addButton(self._postfit_radio, 1)
        layout.addWidget(self._postfit_radio)

        layout.addStretch()
        self.setLayout(layout)

    def get_mode(self) -> str:
        """Get the current residual mode.

        Returns:
            "pre-fit" or "post-fit"
        """
        return "pre-fit" if self._prefit_radio.isChecked() else "post-fit"

    def set_mode(self, mode: str) -> None:
        """Set the residual mode.

        Args:
            mode: "pre-fit" or "post-fit"
        """
        if mode == "pre-fit":
            self._prefit_radio.setChecked(True)
        elif mode == "post-fit":
            self._postfit_radio.setChecked(True)
        else:
            logger.warning(f"Invalid residual mode: {mode}")

    def _on_mode_changed(self, mode: str) -> None:
        """Handle residual mode change.

        Args:
            mode: The selected mode
        """
        logger.debug(f"Residual mode changed to: {mode}")
        self.residualModeChanged.emit(mode)


class PlkFitStatsWidget(QWidget):
    """Widget for displaying fit statistics and results."""

    # Signals
    residualModeChanged = pyqtSignal(str)  # "pre-fit" or "post-fit"

    def __init__(self, parent: QWidget | None = None) -> None:
        """Initialize the fit statistics widget.

        Args:
            parent: Optional parent widget
        """
        super().__init__(parent)
        self._residual_switch = None
        self._stats_group = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the UI with statistics display and residual switching."""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Residual mode switch
        self._residual_switch = PlkResidualSwitchWidget()
        self._residual_switch.residualModeChanged.connect(self._on_residual_mode_changed)
        layout.addWidget(self._residual_switch)

        # Statistics group
        self._stats_group = QGroupBox("Fit Statistics")
        stats_layout = QFormLayout()

        # Chi-squared
        self._chi2_label = QLabel("N/A")
        stats_layout.addRow("Chi-squared:", self._chi2_label)

        # RMS
        self._rms_label = QLabel("N/A")
        stats_layout.addRow("RMS (μs):", self._rms_label)

        # Degrees of freedom
        self._dof_label = QLabel("N/A")
        stats_layout.addRow("DOF:", self._dof_label)

        # Reduced chi-squared
        self._reduced_chi2_label = QLabel("N/A")
        stats_layout.addRow("Reduced χ²:", self._reduced_chi2_label)

        # Number of TOAs
        self._ntoa_label = QLabel("N/A")
        stats_layout.addRow("TOAs:", self._ntoa_label)

        # Number of parameters
        self._npar_label = QLabel("N/A")
        stats_layout.addRow("Parameters:", self._npar_label)

        self._stats_group.setLayout(stats_layout)
        layout.addWidget(self._stats_group)

        # Parameter changes group
        self._changes_group = QGroupBox("Parameter Changes")
        changes_layout = QVBoxLayout()

        self._changes_label = QLabel("No fit performed yet")
        self._changes_label.setWordWrap(True)
        changes_layout.addWidget(self._changes_label)

        self._changes_group.setLayout(changes_layout)
        layout.addWidget(self._changes_group)

        # Fit status
        self._status_group = QGroupBox("Fit Status")
        status_layout = QVBoxLayout()

        self._status_label = QLabel("Ready to fit")
        self._status_label.setStyleSheet("color: green; font-weight: bold;")
        status_layout.addWidget(self._status_label)

        self._status_group.setLayout(status_layout)
        layout.addWidget(self._status_group)

        layout.addStretch()
        self.setLayout(layout)

    def get_residual_mode(self) -> str:
        """Get the current residual mode.

        Returns:
            "pre-fit" or "post-fit"
        """
        return self._residual_switch.get_mode()

    def set_residual_mode(self, mode: str) -> None:
        """Set the residual mode.

        Args:
            mode: "pre-fit" or "post-fit"
        """
        self._residual_switch.set_mode(mode)

    def update_fit_statistics(self, stats: dict[str, Any]) -> None:
        """Update the displayed fit statistics.

        Args:
            stats: Dictionary containing fit statistics
        """
        # Update chi-squared
        chi2 = stats.get("chi2", "N/A")
        self._chi2_label.setText(str(chi2))

        # Update RMS
        rms = stats.get("rms", "N/A")
        self._rms_label.setText(str(rms))

        # Update degrees of freedom
        dof = stats.get("dof", "N/A")
        self._dof_label.setText(str(dof))

        # Update reduced chi-squared
        reduced_chi2 = stats.get("reduced_chi2", "N/A")
        self._reduced_chi2_label.setText(str(reduced_chi2))

        # Update number of TOAs
        ntoa = stats.get("ntoa", "N/A")
        self._ntoa_label.setText(str(ntoa))

        # Update number of parameters
        npar = stats.get("npar", "N/A")
        self._npar_label.setText(str(npar))

        logger.debug(f"Updated fit statistics: {stats}")

    def update_parameter_changes(self, changes: dict[str, Any]) -> None:
        """Update the displayed parameter changes.

        Args:
            changes: Dictionary containing parameter changes
        """
        if not changes:
            self._changes_label.setText("No significant parameter changes")
            return

        # Format parameter changes
        change_text = []
        for param, change_info in changes.items():
            if isinstance(change_info, dict):
                old_val = change_info.get("old", "N/A")
                new_val = change_info.get("new", "N/A")
                change_text.append(f"{param}: {old_val} → {new_val}")
            else:
                change_text.append(f"{param}: {change_info}")

        self._changes_label.setText("\n".join(change_text))
        logger.debug(f"Updated parameter changes: {changes}")

    def update_fit_status(self, status: str, is_error: bool = False) -> None:
        """Update the fit status display.

        Args:
            status: Status message
            is_error: Whether this is an error status
        """
        self._status_label.setText(status)

        if is_error:
            self._status_label.setStyleSheet("color: red; font-weight: bold;")
        elif "complete" in status.lower():
            self._status_label.setStyleSheet("color: green; font-weight: bold;")
        elif "progress" in status.lower():
            self._status_label.setStyleSheet("color: blue; font-weight: bold;")
        else:
            self._status_label.setStyleSheet("color: black; font-weight: bold;")

        logger.debug(f"Updated fit status: {status}")

    def clear_statistics(self) -> None:
        """Clear all displayed statistics."""
        self._chi2_label.setText("N/A")
        self._rms_label.setText("N/A")
        self._dof_label.setText("N/A")
        self._reduced_chi2_label.setText("N/A")
        self._ntoa_label.setText("N/A")
        self._npar_label.setText("N/A")
        self._changes_label.setText("No fit performed yet")
        self._status_label.setText("Ready to fit")
        self._status_label.setStyleSheet("color: green; font-weight: bold;")

    def _on_residual_mode_changed(self, mode: str) -> None:
        """Handle residual mode change.

        Args:
            mode: The selected mode
        """
        logger.debug(f"Residual mode changed to: {mode}")
        self.residualModeChanged.emit(mode)
