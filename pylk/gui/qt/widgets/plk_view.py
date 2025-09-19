"""Qt PlkView using core adapters."""

from __future__ import annotations

import os
import tempfile
from typing import Any

import astropy.units as u
import numpy as np
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt6.QtCore import QEvent, Qt, Slot
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from pylk.core.logging_config import get_logger
from pylk.core.models.pulsar import PulsarModel
from pylk.core.performance_monitor import get_performance_monitor

logger = get_logger(__name__)


class PlkView(QWidget):
    """Matplotlib-based view for displaying pulsar data plots using Qt adapters."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._model: PulsarModel | None = None

        # Performance optimization: Simple state tracking flags
        self._residuals_dirty = True
        self._plot_dirty = True
        self._selection_dirty = True

        # Selection change tracking for performance optimization
        self._last_selection_state = None

        # Zoom state management
        self._has_meaningful_zoom = False
        self._stored_xlim = None
        self._stored_ylim = None

        # Performance monitoring
        self._perf_monitor = get_performance_monitor()

        self._setup_ui()
        self._setup_interaction()

    def _setup_ui(self) -> None:
        """Set up the UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Create matplotlib figure with flexible sizing
        self._figure = Figure(figsize=(8, 5), dpi=100)
        self._canvas = FigureCanvas(self._figure)

        # Set size policies for proper resizing
        self._canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._canvas.setMinimumSize(600, 300)  # Reduced minimum size for better fit

        layout.addWidget(self._canvas)

        # Create toolbar with save button
        toolbar_layout = QHBoxLayout()
        self._save_button = QPushButton("Save Plot...")
        self._save_button.clicked.connect(self._save_plot)
        toolbar_layout.addWidget(self._save_button)
        toolbar_layout.addStretch()
        layout.addLayout(toolbar_layout)

        # Set up the plot with proper margins
        self._ax = self._figure.add_subplot(111)
        self._ax.set_xlabel("MJD")
        self._ax.set_ylabel("Residual (μs)")
        self._ax.grid(True, alpha=0.3)
        self._ax.set_title("No data loaded")

        # Ensure the subplot uses the full available space
        self._figure.tight_layout()

        # Set size policy for the widget itself
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def _setup_interaction(self) -> None:
        """Set up matplotlib event handlers for interaction."""
        # Constants from reference implementation
        self._click_dist = 0.0005  # Distance threshold for point selection

        # Interaction state
        self._drag_start = None
        self._drag_rectangle = None
        self._is_dragging = False

        # Connect matplotlib events
        self._canvas.mpl_connect("button_press_event", self._on_click)
        self._canvas.mpl_connect("button_release_event", self._on_release)
        self._canvas.mpl_connect("motion_notify_event", self._on_motion)
        self._canvas.mpl_connect("key_press_event", self._on_key_press)
        self._canvas.mpl_connect("scroll_event", self._on_scroll)

        # Enable zoom and pan functionality
        from matplotlib.widgets import Cursor

        self._cursor = Cursor(self._ax, useblit=True, color="red", linewidth=1)

        # Enable matplotlib's built-in navigation (zoom, pan, etc.)
        self._ax.set_navigate(True)

        # Set focus policy to receive key events
        from PyQt6.QtCore import Qt

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._canvas.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def showEvent(self, event: QEvent) -> None:
        """Ensure proper sizing when the widget is shown."""
        super().showEvent(event)  # type: ignore[arg-type]
        self._ensure_minimum_width()

        # Set focus to canvas after widget is shown
        from PyQt6.QtCore import QTimer

        QTimer.singleShot(100, self.setFocusToCanvas)

    def resizeEvent(self, event: QEvent) -> None:
        """Handle resize events to maintain proper sizing."""
        super().resizeEvent(event)  # type: ignore[arg-type]
        # Use a timer to avoid infinite recursion during resize
        from PyQt6.QtCore import QTimer

        QTimer.singleShot(0, self._ensure_minimum_width)

    def _ensure_minimum_width(self) -> None:
        """Ensure the widget takes up at least 80% of the main window width."""
        parent = self.parent()
        if parent and hasattr(parent, "width"):
            parent_width = parent.width()
            min_width = int(parent_width * 0.8)  # 80% of parent width
            current_width = self.width()

            if current_width < min_width:
                # Resize to at least 80% of parent width
                self.resize(min_width, self.height())
                logger.debug(
                    f"Resized PlkView to {min_width}px (80% of parent width {parent_width}px)"
                )

    def set_model(self, model: PulsarModel) -> None:
        """Connect to a PulsarModel's signals.

        Args:
            model: PulsarModel instance with Qt signals
        """
        # Track if this is a new model (different from current)
        is_new_model = self._model is not model

        if self._model:
            # Disconnect from previous model
            try:
                self._model.dataResidualsChanged.disconnect(self.on_residuals_changed)
                self._model.dataPlotRescaleRequested.disconnect(self._rescale_plot)
            except (AttributeError, TypeError):
                pass

        self._model = model

        if self._model and hasattr(self._model, "dataResidualsChanged"):
            self._model.dataResidualsChanged.connect(self.on_residuals_changed)

        if self._model and hasattr(self._model, "dataPlotRescaleRequested"):
            self._model.dataPlotRescaleRequested.connect(self._rescale_plot)

        if self._model and hasattr(self._model, "dataSelectionChanged"):
            self._model.dataSelectionChanged.connect(self._on_selection_changed)
        else:
            logger.debug("No dataSelectionChanged signal available on model")

        # Reset dirty flags when setting a new model
        if is_new_model:
            self._residuals_dirty = True
            self._plot_dirty = True
            self._selection_dirty = True
            # Reset zoom state for new model
            self._has_meaningful_zoom = False
            self._stored_xlim = None
            self._stored_ylim = None

        # If model already has residuals data, plot it immediately
        if self._model and (
            hasattr(self._model, "residuals")
            and getattr(self._model, "residuals", None) is not None
        ):
            # Pass the new model flag to control zoom behavior
            self._plot_current_residuals(is_new_model=is_new_model)

    def _update_residuals_if_needed(self) -> None:
        """Update residuals only if dirty flag is set (lazy update pattern).

        This follows the pintk pattern of only computing residuals when necessary.
        """
        if not self._residuals_dirty or not self._model:
            return

        # Mark residuals as clean before computation
        self._residuals_dirty = False

        # Time the residuals computation
        with self._perf_monitor.time_operation("residuals_computation"):
            # Trigger residuals computation through the model
            if hasattr(self._model, "_pulsar") and hasattr(self._model._pulsar, "update_resids"):
                self._model._pulsar.update_resids()
                logger.debug("Updated residuals (lazy update)")
            elif hasattr(self._model, "update_residuals"):
                self._model.update_residuals()
                logger.debug("Updated residuals via model (lazy update)")

    def _mark_residuals_dirty(self) -> None:
        """Mark residuals as needing update (called when parameters change)."""
        self._residuals_dirty = True
        logger.debug("Marked residuals as dirty")

    def _mark_plot_dirty(self) -> None:
        """Mark plot as needing update (called when UI interactions occur)."""
        self._plot_dirty = True
        logger.debug("Marked plot as dirty")

    def _has_selection_changed(self) -> bool:
        """Check if selection has actually changed (performance optimization).

        Returns:
            True if selection changed, False if unchanged
        """
        if not self._model or not hasattr(self._model, "selected_mask"):
            return False

        current_selection = self._model.selected_mask
        if current_selection is None:
            return False

        # Convert to hashable format for comparison
        current_state = (
            tuple(current_selection)
            if hasattr(current_selection, "__iter__")
            else current_selection
        )

        if self._last_selection_state != current_state:
            self._last_selection_state = current_state
            logger.debug(
                f"Selection changed: {np.sum(current_selection) if hasattr(current_selection, '__iter__') else 'unknown'} TOAs selected"
            )
            return True

        return False

    def _update_plot_if_needed(self) -> None:
        """Update plot only if dirty flag is set (lazy update pattern)."""
        if not self._plot_dirty:
            return

        # Update residuals first if needed
        self._update_residuals_if_needed()

        # Mark plot as clean
        self._plot_dirty = False

        # Time the plot update
        with self._perf_monitor.time_operation("plot_update"):
            # Update the plot
            self._plot_current_residuals()
            logger.debug("Updated plot (lazy update)")

    def _update_plot_only(self) -> None:
        """Update plot without recomputing residuals (performance optimization).

        This method is called for UI interactions that don't require residuals computation,
        such as mouse movements, zooming, or panning.
        """
        if not self._model:
            return

        # Just update the visual plot without touching residuals
        self._plot_current_residuals()
        logger.debug("Updated plot only (no residuals computation)")

    def _plot_current_residuals(self, is_new_model: bool = False) -> None:
        """Plot current residuals from the connected model."""
        if (
            not self._model
            or not hasattr(self._model, "residuals")
            or self._model.residuals is None
        ):
            return

        try:
            # Extract data from the model's residuals and TOAs
            # Handle both PINT and Mock backends
            mjd_data = self._model.toas.get_mjds()
            res_data = self._model.residuals.time_resids
            err_data = self._model.toas.get_errors()

            # Units should be propagated - no manual conversion
            mjd = mjd_data
            res_us = res_data
            err_us = err_data

            # Calculate RMS - handle units properly
            if hasattr(res_us, "unit"):
                # Extract values for RMS calculation
                res_values = res_us.value
                rms_us = float(np.sqrt(np.mean(res_values**2)))
            else:
                # Plain array - use directly
                rms_us = float(np.sqrt(np.mean(res_us**2)))

            n = len(mjd)

            logger.debug(
                f"_plot_current_residuals - data extracted: mjd={len(mjd)}, res={len(res_us)}, err={len(err_us)}"
            )

            payload = {
                "mjd": mjd,
                "res": res_us,
                "err": err_us,
                "rms_us": rms_us,
                "n": n,
                "is_new_model": is_new_model,
            }

            # Use the existing plotting method
            self.on_residuals_changed(payload)

        except Exception as e:
            logger.error(f"Failed to plot current residuals: {e}", exc_info=True)
            self._show_error_plot(str(e))

    @Slot(dict)
    def on_residuals_changed(self, payload: dict[str, Any]) -> None:
        """Handle residuals data and update the plot.

        Args:
            payload: Dictionary with keys: mjd, res, err, rms_us, n
        """
        if not payload or not isinstance(payload, dict):
            self._clear_plot()
            return

        # Clear cached residuals data when residuals change
        if hasattr(self, "_cached_residuals"):
            self._cached_residuals = None

        try:
            # Extract data with safe defaults and type checking
            mjd = payload.get("mjd", [])
            res = payload.get("res", [])
            err = payload.get("err", [])
            rms_us = payload.get("rms_us", 0.0)
            n = payload.get("n", 0)

            # Validate data types and lengths
            # Check for valid data types including Quantity objects
            from astropy.units import Quantity

            if (
                not isinstance(mjd, (list, np.ndarray, Quantity))
                or not isinstance(res, (list, np.ndarray, Quantity))
                or not isinstance(err, (list, np.ndarray, Quantity))
            ):
                logger.warning("Invalid data types in residuals payload")
                self._clear_plot()
                return

            if len(mjd) == 0 or len(res) == 0 or len(err) == 0 or n == 0:
                logger.info("Empty residuals data, clearing plot")
                self._clear_plot()
                return

            # Ensure all arrays have the same length
            if len(mjd) != len(res) or len(mjd) != len(err):
                logger.warning(
                    f"Array length mismatch: mjd={len(mjd)}, res={len(res)}, err={len(err)}"
                )
                self._clear_plot()
                return

            # Store residuals data for selection updates
            self._current_residuals = payload

            # Check if this is a new model - if so, don't preserve zoom
            is_new_model = payload.get("is_new_model", False)

            # Use stored zoom state instead of recalculating
            if self._has_meaningful_zoom and not is_new_model:
                xlim = self._stored_xlim
                ylim = self._stored_ylim
            else:
                xlim = ylim = None

            # Clear previous plot
            self._ax.clear()

            # Handle units for plotting - convert only when needed for display
            # MJDs should be in days, residuals and errors should be in microseconds
            if hasattr(mjd, "to"):
                mjd_vals = mjd.to(u.d).value
            else:
                mjd_vals = mjd

            if hasattr(res, "to"):
                # Convert residuals to microseconds for display
                res_vals = res.to(u.us).value
            else:
                res_vals = res

            if hasattr(err, "to"):
                # Convert errors to microseconds for display
                err_vals = err.to(u.us).value
            else:
                err_vals = err

            # Plot with error bars using consistent colors
            self._ax.errorbar(
                mjd_vals,
                res_vals,
                yerr=err_vals,
                fmt="o",
                markersize=4,
                capsize=3,
                alpha=0.7,
                color="blue",
                label="Pre-fit residuals",
            )

            # Set labels and title
            self._ax.set_xlabel("MJD")
            self._ax.set_ylabel("Residual (μs)")
            self._ax.set_title(f"Pre-Fit Timing Residuals (N={n}, RMS={rms_us:.2f} μs)")
            self._ax.grid(True, alpha=0.3)

            # Add legend
            self._ax.legend()

            # Restore zoom limits only if there was meaningful zoom
            if xlim is not None and ylim is not None:
                self._ax.set_xlim(xlim)
                self._ax.set_ylim(ylim)

            # Optimize layout and refresh the canvas
            self._figure.tight_layout()
            self._canvas.draw()

            # Set focus to canvas for keyboard events (especially important on initial load)
            self.setFocusToCanvas()

            logger.info(f"Updated plot with {n} residuals, RMS = {rms_us:.2f} μs")

            # Cache the residuals data for future use
            self._cached_residuals = payload

        except Exception as e:
            logger.error(f"Failed to update plot: {e}", exc_info=True)
            self._show_error_plot(str(e))

    @Slot(object)
    def _on_selection_changed(self, selected_mask) -> None:
        """Handle selection changes and update the plot.

        Args:
            selected_mask: Boolean array indicating which TOAs are selected
        """
        logger.debug(
            f"Selection changed signal received - mask type: {type(selected_mask)}, sum: {np.sum(selected_mask) if isinstance(selected_mask, np.ndarray) else 'N/A'}"
        )

        if not isinstance(selected_mask, np.ndarray):
            logger.debug("Selection mask is not numpy array, returning")
            return

        if not self._model:
            logger.debug("No model available in _on_selection_changed")
            return

        # Get current residuals data from model
        if (
            not self._model
            or not hasattr(self._model, "residuals")
            or self._model.residuals is None
        ):
            return

        # Get fresh residuals data from model
        residuals = self._model.compute_prefit_residuals()

        if not residuals or not isinstance(residuals, dict):
            return

        # Update the plot with selection
        logger.debug(
            f"Updating plot with selection: {np.sum(selected_mask)}/{len(selected_mask)} TOAs selected"
        )
        self._update_plot_with_selection(selected_mask, residuals)

    def _clear_plot(self) -> None:
        """Clear the current plot."""
        self._ax.clear()
        self._ax.set_xlabel("MJD")
        self._ax.set_ylabel("Residual (μs)")
        self._ax.set_title("No data loaded")
        self._ax.grid(True, alpha=0.3)
        self._canvas.draw()

    def _show_error_plot(self, error_message: str) -> None:
        """Show an error message in the plot area."""
        self._ax.clear()
        self._ax.text(
            0.5,
            0.5,
            f"Error plotting data:\n{error_message}",
            ha="center",
            va="center",
            transform=self._ax.transAxes,
            fontsize=12,
            bbox=dict(boxstyle="round,pad=0.5", facecolor="lightcoral", alpha=0.7),
        )
        self._ax.set_xlim(0, 1)
        self._ax.set_ylim(0, 1)
        self._ax.set_xticks([])
        self._ax.set_yticks([])
        self._canvas.draw()

    def _save_plot(self) -> None:
        """Save the current plot to a file."""
        try:
            # Check if we're in a test environment
            if os.environ.get("PYTEST_CURRENT_TEST") or "pytest" in os.environ.get("_", ""):
                # Use temporary file for tests
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_file:
                    file_path = tmp_file.name
                logger.info(f"Test mode: saving plot to temporary file: {file_path}")
            else:
                # Use file dialog for normal operation
                file_path, _ = QFileDialog.getSaveFileName(
                    self,
                    "Save Plot",
                    "residuals_plot.png",
                    "PNG files (*.png);;All files (*)",
                )

                if not file_path:
                    return  # User cancelled

                # Ensure .png extension
                if not file_path.lower().endswith(".png"):
                    file_path += ".png"

            self._figure.savefig(file_path, dpi=300, bbox_inches="tight")
            logger.info(f"Plot saved to: {file_path}")

        except Exception as e:
            logger.error(f"Failed to save plot: {e}", exc_info=True)

    def _on_click(self, event) -> None:
        """Handle mouse click events."""
        logger.debug(
            f"Click event - button={event.button}, inaxes={event.inaxes}, model_available={self._model is not None}"
        )
        if (
            self._model
            and hasattr(self._model, "selected_mask")
            and self._model.selected_mask is not None
        ):
            logger.debug(
                f"Selection before click: {np.sum(self._model.selected_mask)} TOAs selected"
            )

        if not self._model:
            logger.debug("No model available, returning")
            return

        if event.inaxes != self._ax:
            logger.debug("Click not in axes, returning")
            return

        if event.button == 1:  # Left click
            # Ensure the widget and canvas have focus for keyboard events
            self.setFocus()
            self.setFocusToCanvas()
            self._drag_start = (event.xdata, event.ydata)
            self._is_dragging = False
        elif event.button == 3:  # Right click
            # Ensure the widget and canvas have focus for keyboard events
            self.setFocus()
            self.setFocusToCanvas()
            # Clear any previous drag state for right-click
            self._drag_start = None
            self._is_dragging = False
            # Right click for deleting specific TOA
            if self._model and hasattr(self._model, "delete_toa"):
                # Find which TOA was clicked on
                index = self._coord_to_point(event.xdata, event.ydata)
                if index is not None:
                    logger.debug(f"Deleting TOA at index {index}")
                    self._model.delete_toa(index)
                else:
                    logger.debug("Right-click not on a TOA, nothing to delete")
            else:
                logger.debug("No model or delete method available")

    def _on_release(self, event) -> None:
        """Handle mouse release events."""
        if not self._model:
            return

        if event.inaxes != self._ax:
            return

        # Only handle left click releases (right clicks are handled in _on_click)
        if event.button != 1:
            return

        if event.button == 1:  # Left click
            logger.debug(
                f"Release - is_dragging={self._is_dragging}, drag_start={self._drag_start}"
            )
            if self._is_dragging and self._drag_start:
                # Area selection - only if we actually dragged a reasonable distance
                drag_distance = (
                    (event.xdata - self._drag_start[0]) ** 2
                    + (event.ydata - self._drag_start[1]) ** 2
                ) ** 0.5
                if drag_distance > 5:  # Minimum drag distance in pixels
                    logger.debug("Area selection")
                    x_min, x_max = min(self._drag_start[0], event.xdata), max(
                        self._drag_start[0], event.xdata
                    )
                    y_min, y_max = min(self._drag_start[1], event.ydata), max(
                        self._drag_start[1], event.ydata
                    )

                    # Convert coordinates to match backend units
                    import astropy.units as u

                    # Get backend data to check units
                    mjd_data = self._model.toas.get_mjds()
                    res_data = self._model.residuals.time_resids

                    # Convert coordinates to match backend units
                    if hasattr(mjd_data, "unit"):
                        # Backend has units - convert plot coordinates to match
                        x_min_conv = x_min * u.d if mjd_data.unit == u.d else x_min
                        x_max_conv = x_max * u.d if mjd_data.unit == u.d else x_max
                    else:
                        x_min_conv = x_min
                        x_max_conv = x_max

                    if hasattr(res_data, "unit"):
                        # Backend has units - convert plot coordinates to match
                        if res_data.unit == u.us:
                            # Backend uses microseconds - plot coordinates are already in microseconds
                            y_min_conv = y_min * u.us
                            y_max_conv = y_max * u.us
                        elif res_data.unit == u.s:
                            # Backend uses seconds - convert plot coordinates from microseconds to seconds
                            y_min_conv = (y_min * u.us).to(u.s)
                            y_max_conv = (y_max * u.us).to(u.s)
                        else:
                            # Other units - use as-is
                            y_min_conv = y_min
                            y_max_conv = y_max
                    else:
                        y_min_conv = y_min
                        y_max_conv = y_max

                    self._model.select_area(x_min_conv, x_max_conv, y_min_conv, y_max_conv)
                    self._clear_selection_rectangle()
                    # Only mark residuals as dirty if selection actually changed
                    if self._has_selection_changed():
                        self._mark_residuals_dirty()
                else:
                    # Treat as single point selection
                    logger.debug("Small drag treated as single point selection")
                    index = self._coord_to_point(event.xdata, event.ydata)
                    if index is not None:
                        self._model.toggle_selection(index)
                        # Only mark residuals as dirty if selection actually changed
                        if self._has_selection_changed():
                            self._mark_residuals_dirty()
            elif self._drag_start:
                # Single point selection
                logger.debug("Single point selection")
                index = self._coord_to_point(event.xdata, event.ydata)
                if index is not None:
                    self._model.toggle_selection(index)
                    # Only mark residuals as dirty if selection actually changed
                    if self._has_selection_changed():
                        self._mark_residuals_dirty()
                else:
                    logger.debug(
                        f"Click not on a TOA, preserving current selection. Current selection: {np.sum(self._model.selected_mask) if hasattr(self._model, 'selected_mask') and self._model.selected_mask is not None else 0} TOAs"
                    )
                    # Trigger a visual update to ensure selection is visible after click on empty area
                    if (
                        hasattr(self._model, "selected_mask")
                        and self._model.selected_mask is not None
                        and np.any(self._model.selected_mask)
                    ):
                        # Re-emit the selection signal to trigger visual update
                        self._model.dataSelectionChanged.emit(self._model.selected_mask)
            else:
                logger.debug("No drag_start, no selection")

            self._drag_start = None
            self._is_dragging = False

    def _on_motion(self, event) -> None:
        """Handle mouse motion events (performance optimized).

        Mouse motion events only update visual elements and don't trigger
        residuals computation, following pintk patterns.
        """
        if not self._model:
            return

        # If mouse is outside the axes, don't process motion events
        if event.inaxes != self._ax:
            return

        # Only process motion if we have valid data
        if event.xdata is None or event.ydata is None:
            return

        if self._drag_start and event.button == 1:
            # Only start dragging if we've moved a minimum distance
            drag_distance = (
                (event.xdata - self._drag_start[0]) ** 2 + (event.ydata - self._drag_start[1]) ** 2
            ) ** 0.5
            if drag_distance > 5:  # Minimum drag distance in pixels
                logger.debug(f"Motion - setting is_dragging=True, drag_start={self._drag_start}")
                self._is_dragging = True
                # Draw selection rectangle (visual only, no computation)
                self._draw_selection_rectangle(
                    self._drag_start[0], self._drag_start[1], event.xdata, event.ydata
                )
        elif self._is_dragging and event.button == 1:
            # Continue dragging if already dragging (visual only, no computation)
            self._draw_selection_rectangle(
                self._drag_start[0], self._drag_start[1], event.xdata, event.ydata
            )

    def _on_key_press(self, event) -> None:
        """Handle matplotlib keyboard events - delegate to Qt handler."""
        logger.debug(
            f"Matplotlib _on_key_press called - key='{event.key}', inaxes={event.inaxes}, model_available={self._model is not None}, focus={self.hasFocus()}"
        )
        logger.debug(
            f"Matplotlib _on_key_press - event type: {type(event)}, event name: {event.name if hasattr(event, 'name') else 'no name'}"
        )

        # Convert matplotlib event to Qt event and delegate to Qt handler
        try:
            qt_key = self._map_matplotlib_key_to_qt(event.key)
            if qt_key is not None:
                logger.debug(
                    f"Matplotlib key '{event.key}' mapped to Qt key {qt_key}, delegating to Qt handler"
                )
                from PyQt6.QtGui import QKeyEvent

                qt_event = QKeyEvent(
                    QKeyEvent.Type.KeyPress, qt_key, Qt.KeyboardModifier.NoModifier
                )
                self.keyPressEvent(qt_event)
            else:
                logger.debug(f"Matplotlib key '{event.key}' not mapped, ignoring")
        except Exception as e:
            logger.error(f"Error handling matplotlib key press: {e}", exc_info=True)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Handle Qt key press events (like Qtip does)."""

        if not self._model:
            logger.debug("Qt keyPressEvent - no model, passing to parent")
            # Call parent widget's keyPressEvent, not super()
            if self.parent() and hasattr(self.parent(), "keyPressEvent"):
                self.parent().keyPressEvent(event)
            else:
                super().keyPressEvent(event)
            return

        key = event.key()

        if key == Qt.Key.Key_H:
            logger.debug("Qt Help key pressed")
            self._show_help()
        elif key == Qt.Key.Key_K:
            logger.debug("Qt Rescale key pressed")
            self._rescale_plot()
        elif key == Qt.Key.Key_R:
            logger.debug("Qt Reset key pressed")
            self._reset_selection()
        elif key == Qt.Key.Key_U:
            logger.debug("Qt Unselect key pressed")
            self._unselect_all()
        elif key == Qt.Key.Key_Plus or key == Qt.Key.Key_Equal:
            logger.debug("Qt Zoom in key pressed")
            self._zoom_in()
        elif key == Qt.Key.Key_Minus:
            logger.debug("Qt Zoom out key pressed")
            self._zoom_out()
        elif key == Qt.Key.Key_0:
            logger.debug("Qt Reset zoom key pressed")
            self._reset_zoom()
        else:
            # Pass to parent for other keys
            logger.debug(f"Qt keyPressEvent - unhandled key {key}, passing to parent")
            # Call parent widget's keyPressEvent, not super()
            if self.parent() and hasattr(self.parent(), "keyPressEvent"):
                self.parent().keyPressEvent(event)
            else:
                super().keyPressEvent(event)

    def _show_help(self) -> None:
        """Show help dialog."""
        logger.debug("_show_help called")
        help_text = """
Keyboard Shortcuts:
- h: Show this help
- k: Rescale plot axes
- r: Reset selection
- u: Unselect all TOAs
- +: Zoom in
- -: Zoom out
- 0: Reset zoom

Mouse Controls:
- Left click: Select/deselect TOA
- Right click: Delete selected TOAs
- Click and drag: Area selection
- Mouse wheel: Zoom in/out
- Middle mouse drag: Pan plot
        """
        QMessageBox.information(self, "Pylk Help", help_text)

    def _rescale_plot(self) -> None:
        """Rescale plot axes."""
        logger.debug("_rescale_plot called")
        if hasattr(self, "_ax") and self._ax:
            # Simply rescale the existing plot without recomputing data
            self._ax.relim()
            self._ax.autoscale()
            self._canvas.draw()

    def _reset_selection(self) -> None:
        """Reset selection and recompute residuals."""
        logger.debug("_reset_selection called")
        if self._model and hasattr(self._model, "clear_selection"):
            self._model.clear_selection()
            # Reset selection should also recompute residuals and reset zoom
            if hasattr(self._model, "compute_prefit_residuals"):
                # Force auto-scaling by clearing the stored zoom state
                self._has_meaningful_zoom = False
                self._stored_xlim = None
                self._stored_ylim = None
                residuals = self._model.compute_prefit_residuals()
                if residuals:
                    # Clear plot and redraw with auto-scaling to reset zoom
                    self._ax.clear()
                    self.on_residuals_changed(residuals)

    def _unselect_all(self) -> None:
        """Unselect all TOAs without recomputing residuals."""
        logger.debug("_unselect_all called")
        if self._model and hasattr(self._model, "clear_selection"):
            self._model.clear_selection()
            # Unselect all should NOT recompute residuals, just clear selection

    def _zoom_in(self) -> None:
        """Zoom in on the plot."""
        logger.debug("_zoom_in called")
        if self._ax:
            # Get current limits
            xlim = self._ax.get_xlim()
            ylim = self._ax.get_ylim()

            # Calculate new limits (zoom by factor of 0.8)
            x_center = (xlim[0] + xlim[1]) / 2
            y_center = (ylim[0] + ylim[1]) / 2
            x_range = (xlim[1] - xlim[0]) * 0.8
            y_range = (ylim[1] - ylim[0]) * 0.8

            self._ax.set_xlim(x_center - x_range / 2, x_center + x_range / 2)
            self._ax.set_ylim(y_center - y_range / 2, y_center + y_range / 2)

            # Update stored zoom state
            self._has_meaningful_zoom = True
            self._stored_xlim = self._ax.get_xlim()
            self._stored_ylim = self._ax.get_ylim()

            # Only redraw, don't trigger full plot update
            self._canvas.draw()

    def _zoom_out(self) -> None:
        """Zoom out on the plot."""
        logger.debug("_zoom_out called")
        if self._ax:
            # Get current limits
            xlim = self._ax.get_xlim()
            ylim = self._ax.get_ylim()

            # Calculate new limits (zoom by factor of 1.25)
            x_center = (xlim[0] + xlim[1]) / 2
            y_center = (ylim[0] + ylim[1]) / 2
            x_range = (xlim[1] - xlim[0]) * 1.25
            y_range = (ylim[1] - ylim[0]) * 1.25

            self._ax.set_xlim(x_center - x_range / 2, x_center + x_range / 2)
            self._ax.set_ylim(y_center - y_range / 2, y_center + y_range / 2)

            # Update stored zoom state
            self._has_meaningful_zoom = True
            self._stored_xlim = self._ax.get_xlim()
            self._stored_ylim = self._ax.get_ylim()

            # Only redraw, don't trigger full plot update
            self._canvas.draw()

    def _reset_zoom(self) -> None:
        """Reset zoom to show all data."""
        logger.debug("_reset_zoom called")
        if self._ax:
            self._ax.relim()
            self._ax.autoscale()

            # Reset stored zoom state
            self._has_meaningful_zoom = False
            self._stored_xlim = None
            self._stored_ylim = None

            self._canvas.draw()

    def _on_scroll(self, event) -> None:
        """Handle mouse wheel scroll events for zooming."""
        if not event.inaxes:
            return

        # Prevent excessive zoom operations
        if hasattr(self, "_last_zoom_time"):
            import time

            current_time = time.time()
            if current_time - self._last_zoom_time < 0.1:  # 100ms debounce
                return
            self._last_zoom_time = current_time
        else:
            import time

            self._last_zoom_time = time.time()

        if event.step > 0:
            # Scroll up - zoom in
            self._zoom_in()
        else:
            # Scroll down - zoom out
            self._zoom_out()

    def _map_matplotlib_key_to_qt(self, mpl_key: str) -> Qt.Key | None:
        """Map matplotlib key to Qt key."""
        key_map = {
            "h": Qt.Key.Key_H,
            "k": Qt.Key.Key_K,
            "r": Qt.Key.Key_R,
            "u": Qt.Key.Key_U,
            "+": Qt.Key.Key_Plus,
            "=": Qt.Key.Key_Equal,
            "-": Qt.Key.Key_Minus,
            "0": Qt.Key.Key_0,
        }
        return key_map.get(mpl_key.lower())

    def setFocusToCanvas(self) -> None:
        """Set focus to the matplotlib canvas (like Qtip does)."""
        self._canvas.setFocus()

    def _coord_to_point(self, x: float, y: float) -> int | None:
        """Convert click coordinates to TOA index."""
        if not self._model:
            logger.debug(f"_coord_to_point - model not available: {self._model is None}")
            return None

        try:
            logger.debug(
                f"_coord_to_point - model has toas: {hasattr(self._model, 'toas')}, residuals: {hasattr(self._model, 'residuals')}"
            )
            if not hasattr(self._model, "toas") or not hasattr(self._model, "residuals"):
                logger.debug("_coord_to_point - missing toas or residuals")
                return None

            # Use cached residuals data if available, otherwise get fresh data
            if hasattr(self, "_cached_residuals") and self._cached_residuals:
                residuals = self._cached_residuals
                mjd = residuals.get("mjd", [])
                res_us = residuals.get("res", [])
                logger.debug(
                    f"_coord_to_point - using cached residuals data lengths: mjd={len(mjd)}, res={len(res_us)}"
                )
            else:
                # Get fresh residuals data from model to ensure consistent lengths
                residuals = self._model.compute_prefit_residuals()
                if residuals and isinstance(residuals, dict):
                    mjd = residuals.get("mjd", [])
                    res_us = residuals.get("res", [])
                    # Cache the data for future use
                    self._cached_residuals = residuals
                    logger.debug(
                        f"_coord_to_point - using fresh residuals data lengths: mjd={len(mjd)}, res={len(res_us)}"
                    )
                else:
                    # No data available
                    logger.debug("_coord_to_point - no residuals data available")
                    return None

            # Validate data lengths match
            if len(mjd) != len(res_us):
                logger.debug(
                    f"ERROR - _coord_to_point data length mismatch: mjd={len(mjd)}, res={len(res_us)}"
                )
                return None

            # Get current axis limits for distance calculation
            xlim = self._ax.get_xlim()
            ylim = self._ax.get_ylim()

            # Calculate normalized distance - ensure units compatibility
            # Extract values from quantities if they have units, otherwise use as-is
            if hasattr(mjd, "value"):
                mjd_vals = mjd.value  # Extract dimensionless values for distance calculation
            else:
                mjd_vals = mjd

            if hasattr(res_us, "value"):
                res_vals = res_us.value  # Extract dimensionless values for distance calculation
            else:
                res_vals = res_us

            # Now all values are dimensionless and compatible for arithmetic
            dist = ((mjd_vals - x) / (xlim[1] - xlim[0])) ** 2 + (
                (res_vals - y) / (ylim[1] - ylim[0])
            ) ** 2
            min_idx = np.argmin(dist)

            if dist[min_idx] < self._click_dist:
                return int(min_idx)  # Convert numpy int64 to Python int
            else:
                return None

        except Exception as e:
            logger.error(f"Failed to convert coordinates to point: {e}")
            return None

    def _draw_selection_rectangle(self, x1: float, y1: float, x2: float, y2: float) -> None:
        """Draw selection rectangle during drag."""
        # Clear previous rectangle safely
        if self._drag_rectangle:
            try:
                self._drag_rectangle.remove()
            except (NotImplementedError, AttributeError):
                # If removal fails, just clear the reference
                pass
            self._drag_rectangle = None

        import matplotlib.pyplot as plt

        self._drag_rectangle = self._ax.add_patch(
            plt.Rectangle(
                (min(x1, x2), min(y1, y2)),
                abs(x2 - x1),
                abs(y2 - y1),
                fill=False,
                edgecolor="gray",
                alpha=0.5,
                linestyle="--",
            )
        )
        # Use draw() to ensure proper rendering
        self._canvas.draw()

    def _clear_selection_rectangle(self) -> None:
        """Remove selection rectangle."""
        if self._drag_rectangle:
            try:
                self._drag_rectangle.remove()
            except (NotImplementedError, AttributeError):
                # If removal fails, just clear the reference
                pass
            self._drag_rectangle = None
            # Use draw() to ensure proper rendering
            self._canvas.draw()

    def _update_plot_with_selection(self, selected_mask: np.ndarray, residuals: dict) -> None:
        """Update the plot to show selected/unselected TOAs with different colors."""
        # Update plot with selection

        if not self._model:
            logger.debug("_update_plot_with_selection - no model available")
            return

        try:
            # Use stored zoom state instead of recalculating
            if self._has_meaningful_zoom:
                xlim = self._stored_xlim
                ylim = self._stored_ylim
                logger.debug(f"Using stored zoom: x={xlim}, y={ylim}")
            else:
                xlim = ylim = None
                logger.debug("No stored zoom state, will auto-scale")

            # Clear the current plot
            self._ax.clear()
            # Get the data from residuals dict
            mjd = residuals.get("mjd", [])
            res_us = residuals.get("res", [])
            err = residuals.get("err", [])

            if len(mjd) == 0 or len(res_us) == 0:
                logger.debug("_update_plot_with_selection - no data available")
                return

            # Validate data lengths match
            if len(mjd) != len(res_us):
                logger.debug(f"ERROR - MJD length ({len(mjd)}) != residuals length ({len(res_us)})")
                return

            # Validate selection mask length matches data
            if len(selected_mask) != len(mjd):
                logger.debug(
                    f"ERROR - Selection mask length ({len(selected_mask)}) != data length ({len(mjd)})"
                )
                return

            # Convert to plain arrays for plotting (extract values from Quantity objects)
            # Handle units properly - convert to display units before extracting values
            if hasattr(mjd, "to"):
                mjd_vals = mjd.to(u.d).value
            else:
                mjd_vals = mjd.value if hasattr(mjd, "value") else mjd

            if hasattr(res_us, "to"):
                # Convert residuals to microseconds for display
                res_vals = res_us.to(u.us).value
            else:
                res_vals = res_us.value if hasattr(res_us, "value") else res_us

            if hasattr(err, "to"):
                # Convert errors to microseconds for display
                err_vals = err.to(u.us).value
            else:
                err_vals = err.value if hasattr(err, "value") else err

            # Plot unselected TOAs in blue
            unselected_mask = ~selected_mask
            if np.any(unselected_mask):
                self._ax.errorbar(
                    mjd_vals[unselected_mask],
                    res_vals[unselected_mask],
                    yerr=err_vals[unselected_mask],
                    fmt="o",
                    markersize=4,
                    capsize=3,
                    alpha=0.7,
                    color="blue",
                    label=f"Unselected ({np.sum(unselected_mask)})",
                )
            # Plot selected TOAs in orange (larger markers)
            if np.any(selected_mask):
                self._ax.errorbar(
                    mjd_vals[selected_mask],
                    res_vals[selected_mask],
                    yerr=err_vals[selected_mask],
                    fmt="o",
                    markersize=6,
                    capsize=4,
                    alpha=0.8,
                    color="orange",
                    label=f"Selected ({np.sum(selected_mask)})",
                )
            # Set labels and title
            self._ax.set_xlabel("MJD")
            self._ax.set_ylabel("Residual (μs)")
            self._ax.grid(True, alpha=0.3)
            self._ax.set_title(f"TOA Residuals - {np.sum(selected_mask)}/{len(mjd)} selected")

            # Add legend if there are selections
            if np.any(selected_mask):
                self._ax.legend()

            # Restore zoom limits only if there was meaningful zoom
            if xlim is not None and ylim is not None:
                self._ax.set_xlim(xlim)
                self._ax.set_ylim(ylim)

            # Optimize layout and redraw the canvas
            self._figure.tight_layout()
            self._canvas.draw()

            # Force canvas update
            self._canvas.flush_events()

            # Ensure plot is visible and updated
            self._canvas.update()

            # Add essential info logging for user actions
            logger.info(f"Plot updated: {np.sum(selected_mask)}/{len(mjd)} TOAs selected")

        except Exception as e:
            logger.error(f"Failed to update plot with selection: {e}", exc_info=True)

    def _debug_plot_state(self, stage: str) -> None:
        """Debug utility to show current plot state."""
        logger.debug(f"PLOT STATE ({stage})")
        logger.debug(f"  - Axes exists: {self._ax is not None}")
        logger.debug(f"  - Canvas exists: {self._canvas is not None}")
        if self._ax:
            logger.debug(f"  - Axes title: {self._ax.get_title()}")
            logger.debug(f"  - Axes xlabel: {self._ax.get_xlabel()}")
            logger.debug(f"  - Axes ylabel: {self._ax.get_ylabel()}")
            logger.debug(f"  - Axes collections: {len(self._ax.collections)}")
            logger.debug(f"  - Axes lines: {len(self._ax.lines)}")
            logger.debug(f"  - Axes patches: {len(self._ax.patches)}")
            logger.debug(f"  - Axes text: {len(self._ax.texts)}")
        if self._canvas:
            logger.debug(f"  - Canvas figure: {self._canvas.figure is not None}")
            logger.debug(f"  - Canvas visible: {self._canvas.isVisible()}")
        logger.debug(f"PLOT STATE ({stage}) - END")

    def _debug_visual_pipeline(self) -> None:
        """Debug utility to trace visual update pipeline."""
        logger.debug("VISUAL PIPELINE TRACE")
        logger.debug(f"  - Model available: {self._model is not None}")
        logger.debug(f"  - Model residuals: {hasattr(self._model, 'residuals')}")
        logger.debug(f"  - Model selected_mask: {hasattr(self._model, 'selected_mask')}")
        if hasattr(self._model, "selected_mask") and self._model.selected_mask is not None:
            logger.debug(f"  - Selected mask sum: {np.sum(self._model.selected_mask)}")
        logger.debug("VISUAL PIPELINE TRACE - END")

    def _debug_selection_rendering(self, selected_mask: np.ndarray) -> None:
        """Debug utility for selection visualization."""
        logger.debug("SELECTION RENDERING")
        logger.debug(f"  - Selection mask type: {type(selected_mask)}")
        logger.debug(
            f"  - Selection mask shape: {selected_mask.shape if selected_mask is not None else 'None'}"
        )
        logger.debug(
            f"  - Selection mask sum: {np.sum(selected_mask) if selected_mask is not None else 'None'}"
        )
        logger.debug(
            f"  - Selection mask dtype: {selected_mask.dtype if selected_mask is not None else 'None'}"
        )
        if selected_mask is not None and len(selected_mask) > 0:
            logger.debug(f"  - First 5 selections: {selected_mask[:5]}")
            logger.debug(f"  - Last 5 selections: {selected_mask[-5:]}")
        logger.debug("SELECTION RENDERING - END")

    def _debug_canvas_operations(self) -> None:
        """Debug utility for matplotlib canvas operations."""
        logger.debug("CANVAS OPERATIONS")
        logger.debug(f"  - Canvas exists: {self._canvas is not None}")
        if self._canvas:
            logger.debug(f"  - Canvas figure: {self._canvas.figure is not None}")
            logger.debug(f"  - Canvas visible: {self._canvas.isVisible()}")
            logger.debug(f"  - Canvas enabled: {self._canvas.isEnabled()}")
            logger.debug(f"  - Canvas size: {self._canvas.size()}")
            logger.debug(f"  - Canvas geometry: {self._canvas.geometry()}")
        logger.debug("CANVAS OPERATIONS - END")
