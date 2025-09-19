"""Qt MainWindow using core adapters."""

from __future__ import annotations

import logging
from typing import Any

from PyQt6.QtCore import QByteArray, QEvent, QSettings, Qt
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QSplitter,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from pylk.core.controllers.project import ProjectController
from pylk.core.models.pulsar import PulsarModel
from pylk.core.widgets.central_placeholder import CentralPlaceholder

from .fit_stats_widget import PlkFitStatsWidget
from .parameter_selection_widget import PlkFitBoxesWidget
from .plk_view import PlkView

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(
        self,
        testpulsar: bool = False,
        parfile: str | None = None,
        timfile: str | None = None,
        backend: str = "vela",
    ) -> None:
        super().__init__()
        self.setWindowTitle("Pylk")
        self._par_path: str | None = None
        self._tim_path: str | None = None
        self._testpulsar: bool = testpulsar
        self._backend: str = backend

        # Initialize controller with specified backend (unless testpulsar is used)
        # When testpulsar is used, the backend will be overridden to "mock" in open_mock_project()
        self._project_controller = ProjectController(self, default_backend=backend)
        self._connect_controller_signals()

        # Set minimum window size (matching pintk)
        self.setMinimumSize(1000, 800)

        self._init_ui()
        self._restore_geometry()

        # Connect fitting signals after UI is initialized
        self._connect_fitting_signals()

        # Load files on startup if provided (after UI is initialized)
        if parfile and timfile:
            self._load_files_on_startup(parfile, timfile)
        elif parfile or timfile:
            # Error: both files required
            QMessageBox.critical(
                self, "File Loading Error", "Both PAR and TIM files must be provided"
            )
        elif self._testpulsar:
            # Load mock project if testpulsar flag is set and no files provided
            self._load_mock_project()

    # ---------- UI setup ----------
    def _init_ui(self) -> None:
        self._create_actions()
        self._create_menus()
        self._create_toolbars()
        self._create_statusbar()
        self._create_layout()
        # Show empty plot initially if no project is loaded
        if not self._project_controller.is_project_open:
            self._show_empty_plot()

    def _create_actions(self) -> None:
        # File actions
        self.act_open_par = QAction("Open &PAR…", self)
        self.act_open_par.setShortcut(QKeySequence("Ctrl+O"))
        self.act_open_par.triggered.connect(self._on_open_par)

        self.act_open_tim = QAction("Open &TIM…", self)
        self.act_open_tim.setShortcut(QKeySequence("Ctrl+T"))
        self.act_open_tim.triggered.connect(self._on_open_tim)

        self.act_close = QAction("&Close Project", self)
        self.act_close.setShortcut(QKeySequence("Ctrl+W"))
        self.act_close.triggered.connect(self._on_close_project)

        self.act_quit = QAction("&Quit", self)
        self.act_quit.setShortcut(QKeySequence.StandardKey.Quit)
        self.act_quit.triggered.connect(self.close)

        # Plot actions
        self.act_save_plot = QAction("&Save Plot…", self)
        self.act_save_plot.setShortcut(QKeySequence("Ctrl+S"))
        self.act_save_plot.triggered.connect(self._on_save_plot)
        self.act_save_plot.setEnabled(False)  # Disabled until plot is available

        # Edit/Preferences
        self.act_prefs = QAction("&Preferences…", self)
        self.act_prefs.setShortcut(QKeySequence("Ctrl+,"))
        self.act_prefs.triggered.connect(self._on_prefs)

        # View
        # View actions (dock actions removed - using integrated layout)

        # Help
        self.act_keyboard_shortcuts = QAction("&Keyboard Shortcuts", self)
        self.act_keyboard_shortcuts.triggered.connect(self._on_keyboard_shortcuts)

        self.act_about = QAction("&About Pylk", self)
        self.act_about.triggered.connect(self._on_about)

    def _create_menus(self) -> None:
        m_file = self.menuBar().addMenu("&File")
        m_file.addAction(self.act_open_par)
        m_file.addAction(self.act_open_tim)
        m_file.addSeparator()
        m_file.addAction(self.act_close)
        m_file.addSeparator()
        m_file.addAction(self.act_save_plot)
        m_file.addSeparator()
        m_file.addAction(self.act_quit)

        m_edit = self.menuBar().addMenu("&Edit")
        m_edit.addAction(self.act_prefs)

        # View menu (dock actions removed - using integrated layout)

        m_help = self.menuBar().addMenu("&Help")
        m_help.addAction(self.act_keyboard_shortcuts)
        m_help.addSeparator()
        m_help.addAction(self.act_about)

    def _create_toolbars(self) -> None:
        tb = QToolBar("Main", self)
        tb.setMovable(True)
        tb.setObjectName("MainToolbar")
        tb.addAction(self.act_open_par)
        tb.addAction(self.act_open_tim)
        tb.addSeparator()
        tb.addAction(self.act_close)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, tb)

    def _create_statusbar(self) -> None:
        sb = QStatusBar(self)
        self.setStatusBar(sb)

        # Add backend display (read-only edit box) to status bar
        self.backend_display = QLineEdit()
        self.backend_display.setText("PINT")
        self.backend_display.setReadOnly(True)
        self.backend_display.setMaximumWidth(80)
        self.backend_display.setStyleSheet(
            "QLineEdit { background-color: #f0f0f0; border: 1px solid #ccc; }"
        )

        # Add log level dropdown to status bar
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        self.log_level_combo.setCurrentText("INFO")
        self.log_level_combo.currentTextChanged.connect(self._on_log_level_changed)

        # Add widgets to status bar (right to left order for permanent widgets)
        sb.addPermanentWidget(QLabel("Log Level:"))
        sb.addPermanentWidget(self.log_level_combo)
        sb.addPermanentWidget(QLabel("  |  Backend:"))
        sb.addPermanentWidget(self.backend_display)

        self._set_status("Ready")

    def _create_layout(self) -> None:
        """Create the new integrated layout with parameter panel, options bar, canvas, and results."""
        # Create central widget with custom layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main horizontal layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # Left panel: Parameters
        self.parameter_panel = PlkFitBoxesWidget()
        self.parameter_panel.setMinimumWidth(300)
        self.parameter_panel.setMaximumWidth(400)
        splitter.addWidget(self.parameter_panel)

        # Right side: Vertical layout for options, canvas, results
        right_widget = QWidget()
        right_widget.setMinimumWidth(600)  # Ensure minimum width for canvas
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # Fitting options bar
        self.options_bar = self._create_fitting_options_bar()
        right_layout.addWidget(self.options_bar, 0)  # Fixed height

        # Matplotlib canvas (existing PlkView)
        self.canvas = self._create_matplotlib_canvas()
        right_layout.addWidget(self.canvas, 1)  # Expandable

        # Results panel
        self.results_panel = self._create_results_panel()
        right_layout.addWidget(self.results_panel, 0)  # Fixed height

        # Store central placeholder as a child widget for view switching
        # Note: _central is not added to the layout - it's just a container for view switching
        self._central = CentralPlaceholder(right_widget)
        self._central.hide()  # Initially hidden

        splitter.addWidget(right_widget)

        # Set splitter proportions (25% parameters, 75% right side) for better canvas space
        splitter.setSizes([250, 750])

        # Connect signals
        self._connect_fitting_signals()

    def _create_fitting_options_bar(self) -> QWidget:
        """Create horizontal fitting options bar with two rows."""
        bar = QWidget()
        bar.setFixedHeight(100)  # Increased height for two rows
        main_layout = QVBoxLayout(bar)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)

        # First row: Action buttons and fitter selection
        first_row = QHBoxLayout()
        first_row.setContentsMargins(0, 0, 0, 0)

        # Action buttons
        self.fit_btn = QPushButton("Fit")
        self.refit_btn = QPushButton("Re-fit")
        self.revert_btn = QPushButton("Revert")
        self.reset_btn = QPushButton("Reset")

        # Fitter selection
        self.fitter_combo = QComboBox()
        self.fitter_combo.addItems(["WLSFitter", "GLSFitter", "PowellFitter"])

        # Add to first row
        first_row.addWidget(self.fit_btn)
        first_row.addWidget(self.refit_btn)
        first_row.addWidget(self.revert_btn)
        first_row.addWidget(self.reset_btn)
        first_row.addWidget(QLabel("Fitter:"))
        first_row.addWidget(self.fitter_combo)
        first_row.addStretch()

        # Second row: Options with multi-line checkboxes
        second_row = QHBoxLayout()
        second_row.setContentsMargins(0, 0, 0, 0)

        # Options with multi-line text
        self.subtract_mean_cb = QCheckBox("Subtract\nMean")
        self.random_models_cb = QCheckBox("Random\nModels")
        self.iterations_spin = QSpinBox()
        self.iterations_spin.setRange(1, 1000)
        self.iterations_spin.setValue(10)

        # Add to second row
        second_row.addWidget(self.subtract_mean_cb)
        second_row.addWidget(self.random_models_cb)
        second_row.addWidget(QLabel("Iterations:"))
        second_row.addWidget(self.iterations_spin)
        second_row.addStretch()

        # Add both rows to main layout
        main_layout.addLayout(first_row)
        main_layout.addLayout(second_row)

        return bar

    def _create_matplotlib_canvas(self) -> QWidget:
        """Create matplotlib canvas widget."""
        # Create PlkView as the canvas
        self.canvas = PlkView(self)
        # Don't show empty plot here - let the view switching handle it
        return self.canvas

    def _create_results_panel(self) -> QWidget:
        """Create results panel with fit statistics."""
        panel = PlkFitStatsWidget()
        panel.setFixedHeight(120)
        return panel

    def _connect_fitting_signals(self) -> None:
        """Connect all fitting-related signals."""
        try:
            # Connect parameter panel signals
            if hasattr(self, "parameter_panel"):
                self.parameter_panel.parameterChanged.connect(self._on_parameter_changed)
                self.parameter_panel.componentChanged.connect(self._on_component_changed)

            # Connect options bar signals
            if hasattr(self, "fit_btn"):
                self.fit_btn.clicked.connect(self._on_fit_requested)
                self.refit_btn.clicked.connect(self._on_refit_requested)
                self.revert_btn.clicked.connect(self._on_revert_requested)
                self.reset_btn.clicked.connect(self._on_reset_requested)
                self.fitter_combo.currentTextChanged.connect(self._on_fitter_changed)
                self.subtract_mean_cb.toggled.connect(self._on_subtract_mean_changed)
                self.random_models_cb.toggled.connect(self._on_random_models_changed)
                self.iterations_spin.valueChanged.connect(self._on_iterations_changed)

            # Connect results panel signals
            if hasattr(self, "results_panel"):
                self.results_panel.residualModeChanged.connect(self._on_residual_mode_changed)
        except Exception as e:
            logger.error(f"Error connecting fitting signals: {e}", exc_info=True)

    def _force_layout_update(self) -> None:
        """Force a complete layout update to fix sizing issues."""
        if hasattr(self, "canvas"):
            self.canvas.updateGeometry()
        self.updateGeometry()
        # Force the main window to recalculate its layout
        current_size = self.size()
        self.resize(current_size.width() + 1, current_size.height())
        self.resize(current_size.width() - 1, current_size.height())

    def _show_empty_plot(self) -> None:
        """Show an empty plot with default axes before loading real data."""
        if hasattr(self, "canvas"):
            # Show the canvas first
            self.canvas.show()

            # Create empty plot with default axes

            # Clear any existing plot
            self.canvas._figure.clear()
            ax = self.canvas._figure.add_subplot(111)

            # Set default axes ranges
            ax.set_xlim(54000.0, 60000.0)
            ax.set_ylim(-40, 40)

            # Add labels
            ax.set_xlabel("MJD")
            ax.set_ylabel("Residuals (μs)")
            ax.set_title("Pulsar Timing Residuals")

            # Add grid
            ax.grid(True, alpha=0.3)

            # Refresh the canvas
            self.canvas._canvas.draw()

            logger.debug("Displayed empty plot with default axes")

    # Dock visibility methods removed - using integrated layout

    # ---------- Handlers ----------
    def _on_open_par(self) -> None:
        # Purge mock project if it's loaded
        if self._testpulsar and self._project_controller.is_project_open:
            self._project_controller.close_project()
            self._testpulsar = False
            self._show_placeholder_view()

        path, _ = QFileDialog.getOpenFileName(
            self, "Open PAR file", "", "Par files (*.par);;All files (*)"
        )
        if not path:
            return
        self._par_path = path
        self._set_status(f"Loaded PAR: {path}")
        self._maybe_enable_project()

    def _on_open_tim(self) -> None:
        # Purge mock project if it's loaded
        if self._testpulsar and self._project_controller.is_project_open:
            self._project_controller.close_project()
            self._testpulsar = False
            self._show_placeholder_view()

        path, _ = QFileDialog.getOpenFileName(
            self, "Open TIM file", "", "Tim files (*.tim);;All files (*)"
        )
        if not path:
            return
        self._tim_path = path
        self._set_status(f"Loaded TIM: {path}")
        self._maybe_enable_project()

    def _maybe_enable_project(self) -> None:
        """Initialize project when both PAR and TIM files are loaded."""
        if self._par_path and self._tim_path:
            self._set_status("Loading project...")
            try:
                self._project_controller.open_project(self._par_path, self._tim_path)
            except Exception as e:
                self._set_status(f"Error loading project: {e}")
                QMessageBox.critical(self, "Project Error", f"Failed to load project:\n{e}")
        else:
            which = "PAR missing" if not self._par_path else "TIM missing"
            self._set_status(f"Waiting for files… ({which})")

    def _on_close_project(self) -> None:
        self._par_path = None
        self._tim_path = None
        self._testpulsar = False
        self._project_controller.close_project()
        self._set_status("Project closed.")

    def _load_mock_project(self) -> None:
        """Load a mock project with synthetic data for testing."""
        try:
            self._set_status("Loading mock pulsar data...")
            self._project_controller.open_mock_project()
            self._set_status("Mock pulsar loaded successfully")
        except Exception as e:
            self._set_status(f"Error loading mock project: {e}")
            QMessageBox.critical(self, "Mock Project Error", f"Failed to load mock project:\n{e}")

    def _load_files_on_startup(self, parfile: str, timfile: str) -> None:
        """Load PAR and TIM files on startup."""
        try:
            self._set_status(f"Loading files: {parfile}, {timfile}")
            self._par_path = parfile
            self._tim_path = timfile
            self._testpulsar = False  # Override testpulsar when loading real files
            self._project_controller.open_project(parfile, timfile)
            self._set_status(f"Files loaded successfully: {parfile}, {timfile}")
        except Exception as e:
            self._set_status(f"Error loading files: {e}")
            QMessageBox.critical(
                self,
                "File Loading Error",
                f"Failed to load files:\nPAR: {parfile}\nTIM: {timfile}\n\nError: {e}",
            )

    def _on_prefs(self) -> None:
        QMessageBox.information(
            self,
            "Preferences",
            "Preferences dialog stub.\n\nAdd settings pages for PINT paths, plotting, themes, etc.",
        )

    def _on_save_plot(self) -> None:
        """Handle save plot action."""
        if hasattr(self, "canvas") and self.canvas:
            self.canvas._save_plot()
        else:
            QMessageBox.warning(
                self,
                "No Plot Available",
                "No plot is currently available to save. Please load a PAR+TIM project first.",
            )

    def _on_about(self) -> None:
        QMessageBox.about(
            self,
            "About Pylk",
            "<b>Pylk</b><br>"
            "A Qt6 GUI for PINT (rewrite of pintk).<br><br>"
            "© AEI / MPS — MIT or similar license (TBD).",
        )

    def _on_keyboard_shortcuts(self) -> None:
        """Display keyboard shortcuts help in the terminal."""
        print("DEBUG: Help menu clicked!")
        print("\n" + "=" * 60)
        print("PYLK KEYBOARD SHORTCUTS")
        print("=" * 60)
        print()
        print("TOA Selection and Interaction:")
        print("  r  - Reset selection and plot")
        print("  u  - Unselect all TOAs")
        print("  k  - Rescale axes")
        print("  h  - Show this help")
        print()
        print("Mouse Actions:")
        print("  Left click     - Select/deselect individual TOAs")
        print("  Right click    - Delete selected TOAs")
        print("  Click and drag - Select area (rectangular selection)")
        print()
        print("Visual Feedback:")
        print("  Blue points    - Unselected TOAs")
        print("  Orange points  - Selected TOAs")
        print("  Gray rectangle - Selection area during drag")
        print()
        print("=" * 60)

    # Dock methods removed - using integrated layout

    def _connect_controller_signals(self) -> None:
        """Connect project controller signals to UI updates."""
        self._project_controller.operationProjectLoaded.connect(self._on_project_loaded)
        self._project_controller.operationProjectClosed.connect(self._on_project_closed)

        # Connect fitting operation signals
        self._project_controller.operationFitStarted.connect(self._on_fit_started)
        self._project_controller.operationFitCompleted.connect(self._on_fit_completed)
        self._project_controller.operationFitFailed.connect(self._on_fit_failed)
        self._project_controller.operationFitProgress.connect(self._on_fit_progress)
        self._project_controller.operationParametersChanged.connect(self._on_parameters_changed)
        self._project_controller.operationStatisticsUpdated.connect(self._on_statistics_updated)

        # Fitting panel signals now handled in _connect_fitting_signals()

    def _on_project_loaded(self, model: Any) -> None:
        """Handle project loaded signal."""
        par_name = model.par_path.split("/")[-1] if model.par_path else "Unknown"
        tim_name = model.tim_path.split("/")[-1] if model.tim_path else "Unknown"
        self._set_status(f"Loaded PAR: {par_name} | TIM: {tim_name}")

        # Update backend display
        self._update_backend_display(model.backend_type)

        # Connect model to parameter panel (pass PulsarModel wrapper)
        if hasattr(self, "parameter_panel"):
            self.parameter_panel.set_model(model)

        self._show_plotting_view(model)

    def _on_project_closed(self) -> None:
        """Handle project closed signal."""
        # Reset backend display to default
        self._update_backend_display(self._project_controller.current_backend)
        self._show_placeholder_view()

    def _show_plotting_view(self, model: Any) -> None:
        """Switch to plotting view and connect to model."""
        # Hide placeholder, show canvas (canvas is already in layout)
        if hasattr(self, "_central"):
            self._central.hide()
        if hasattr(self, "canvas"):
            self.canvas.show()

        # Set model and ensure proper sizing
        if hasattr(self, "canvas"):
            self.canvas.set_model(model)
            # Let the layout handle sizing naturally
            self.canvas.updateGeometry()

        # Enable save plot action
        self.act_save_plot.setEnabled(True)

        # Connect to model data signals for status updates
        if hasattr(model, "dataResidualsChanged"):
            model.dataResidualsChanged.connect(self._on_residuals_changed)
        if hasattr(model, "dataParameterValuesChanged"):
            model.dataParameterValuesChanged.connect(self._on_parameter_values_changed)
        if hasattr(model, "dataModelStateChanged"):
            model.dataModelStateChanged.connect(self._on_model_state_changed)

        # Compute and emit residuals after signal connections are made
        # This ensures PlkView receives the signal and displays residuals immediately
        model.compute_prefit_residuals()

    def _show_placeholder_view(self) -> None:
        """Switch back to placeholder view."""
        # Only show empty plot if no project is loaded
        if hasattr(self, "canvas"):
            self.canvas.show()
            # Only show empty plot if no project is currently loaded
            if not self._project_controller.is_project_open:
                self._show_empty_plot()
        if hasattr(self, "_central"):
            self._central.hide()

        # Disable save plot action
        self.act_save_plot.setEnabled(False)

    def _on_residuals_changed(self, payload: dict[str, Any]) -> None:
        """Handle residuals changed signal for status updates."""
        if payload and isinstance(payload, dict):
            n = payload.get("n", 0)
            rms_us = payload.get("rms_us", 0.0)

            # Get current PAR/TIM names for context
            par_name = "Unknown"
            tim_name = "Unknown"
            if hasattr(self, "_project_controller") and self._project_controller.model:
                if self._project_controller.model.par_path:
                    par_name = self._project_controller.model.par_path.split("/")[-1]
                if self._project_controller.model.tim_path:
                    tim_name = self._project_controller.model.tim_path.split("/")[-1]

            self._set_status(
                f"Loaded PAR: {par_name} | TIM: {tim_name} | TOAs: {n} | RMS: {rms_us:.2f} μs"
            )

    def _on_fit_requested(self) -> None:
        """Handle fit requested signal."""
        try:
            if not self._project_controller.is_active():
                self._set_status("No active project to fit")
                return

            # Get selected parameters from parameter panel
            if hasattr(self, "parameter_panel"):
                selected_params = self.parameter_panel.get_selected_parameters()
            else:
                selected_params = []

            # Get fitting options from options bar
            fitting_options = {
                "fitter": (
                    self.fitter_combo.currentText()
                    if hasattr(self, "fitter_combo")
                    else "WLSFitter"
                ),
                "subtract_mean": (
                    self.subtract_mean_cb.isChecked()
                    if hasattr(self, "subtract_mean_cb")
                    else False
                ),
                "random_models": (
                    self.random_models_cb.isChecked()
                    if hasattr(self, "random_models_cb")
                    else False
                ),
                "iterations": (
                    self.iterations_spin.value() if hasattr(self, "iterations_spin") else 10
                ),
            }

            # Perform fit through project controller
            self._project_controller.perform_fit(selected_params, fitting_options)
        except Exception as e:
            logger.error(f"Error in fit requested handler: {e}", exc_info=True)
            self._set_status(f"Fit error: {str(e)}")

    def _on_refit_requested(self) -> None:
        """Handle re-fit requested signal."""
        try:
            if not self._project_controller.is_active():
                self._set_status("No active project to re-fit")
                return

            # Perform re-fit through project controller
            self._project_controller.perform_refit()
        except Exception as e:
            logger.error(f"Error in refit requested handler: {e}", exc_info=True)
            self._set_status(f"Re-fit error: {str(e)}")

    def _on_revert_requested(self) -> None:
        """Handle revert requested signal."""
        try:
            if not self._project_controller.is_active():
                self._set_status("No active project to revert")
                return

            # Perform revert through project controller
            self._project_controller.revert_fit()
        except Exception as e:
            logger.error(f"Error in revert requested handler: {e}", exc_info=True)
            self._set_status(f"Revert error: {str(e)}")

    def _on_reset_requested(self) -> None:
        """Handle reset requested signal."""
        try:
            if not self._project_controller.is_active():
                self._set_status("No active project to reset")
                return

            # Perform reset through project controller
            self._project_controller.reset_fit()
        except Exception as e:
            logger.error(f"Error in reset requested handler: {e}", exc_info=True)
            self._set_status(f"Reset error: {str(e)}")

    def _on_fit_started(self) -> None:
        """Handle fit started signal."""
        self._set_status("Fitting in progress...")

    def _on_fit_completed(self, results: dict[str, Any]) -> None:
        """Handle fit completed signal."""
        self._set_status("Fit completed successfully")

        # Update results panel if available
        if hasattr(self, "results_panel"):
            # Update statistics if provided
            if "statistics" in results:
                self.results_panel.update_fit_statistics(results["statistics"])

            # Update parameter changes if provided
            if "parameters" in results:
                self.results_panel.update_parameter_changes(results["parameters"])

        # Update plot to show post-fit residuals
        self._update_plot_after_fit()

    def _update_plot(self, use_postfit: bool = False) -> None:
        """Unified plot update method with consistent logic.

        This method provides a single source of truth for plot updates, eliminating
        code duplication and ensuring consistent behavior across all plot update scenarios.
        It handles both prefit and postfit residual data sources intelligently.

        Args:
            use_postfit: If True, force use of postfit residuals; otherwise use
                        intelligent residual selection via get_current_residuals()

        Behavior:
            - Validates project controller and model availability
            - Selects appropriate residual data source based on use_postfit parameter
            - Updates canvas with residual data if available
            - Handles selection mask updates for data filtering
            - Includes comprehensive error handling and logging

        Data Source Selection:
            - use_postfit=True: Always uses get_postfit_residuals()
            - use_postfit=False: Uses get_current_residuals() for intelligent selection

        Example:
            >>> window._update_plot(use_postfit=False)  # Use intelligent selection
            >>> window._update_plot(use_postfit=True)   # Force postfit residuals
        """
        if not self._project_controller.is_active():
            return

        model = self._project_controller._model
        if not hasattr(model, "_pulsar") or not model._pulsar:
            return

        try:
            # Get residuals data based on context
            if use_postfit:
                residuals_data = model.get_postfit_residuals()
            else:
                residuals_data = (
                    model.get_current_residuals()
                )  # Clearer than get_prefit_residuals()

            # Update plot
            if hasattr(self, "canvas") and self.canvas and residuals_data:
                if hasattr(self.canvas, "on_residuals_changed"):
                    self.canvas.on_residuals_changed(residuals_data)
                    logger.debug("Updated plot")

                # Update selection if available
                if hasattr(model, "_selected_mask") and model._selected_mask is not None:
                    if hasattr(self.canvas, "_update_plot_with_selection"):
                        self.canvas._update_plot_with_selection(
                            model._selected_mask, residuals_data
                        )
                        logger.debug("Updated plot selection")

        except Exception as e:
            logger.error(f"Failed to update plot: {e}")

    def _ensure_posepoch_for_astrometry(self, model: PulsarModel) -> None:
        """Ensure POSEPOCH is defined when fitting astrometric parameters.

        This is GUI-specific logic that should not be in the model layer.
        Similar epoch parameters include PEPOCH (pulse epoch) and DMEPOCH (dispersion measure epoch).
        """
        if not model._pulsar or not model._pulsar.model:
            return

        pint_model = model._pulsar.model
        astrometric_params = ["PMRA", "PMDEC", "PX"]
        has_free_astrometric = any(
            param_name in pint_model.free_params for param_name in astrometric_params
        )

        if has_free_astrometric:
            if not hasattr(pint_model, "POSEPOCH") or pint_model.POSEPOCH.quantity is None:
                if hasattr(pint_model, "PEPOCH") and pint_model.PEPOCH.quantity is not None:
                    try:
                        from pint.models.parameter import floatParameter

                        # Create POSEPOCH parameter with PEPOCH value
                        posepoch = floatParameter(
                            name="POSEPOCH",
                            value=pint_model.PEPOCH.quantity.value,
                            units=pint_model.PEPOCH.units,
                            description="Position epoch",
                            frozen=True,
                        )

                        # Add to model
                        pint_model.add_param(posepoch, setup=True)
                        logger.debug(
                            f"Set POSEPOCH = {pint_model.PEPOCH.quantity.value} for astrometric fitting"
                        )

                    except Exception as e:
                        logger.warning(f"Failed to set POSEPOCH: {e}")
                        # Try to set it directly
                        try:
                            pint_model.POSEPOCH.value = pint_model.PEPOCH.value
                            pint_model.POSEPOCH.frozen = True
                            logger.debug(
                                f"Set POSEPOCH = {pint_model.PEPOCH.value} for astrometric fitting"
                            )
                        except Exception as e2:
                            logger.error(f"Failed to set POSEPOCH directly: {e2}")

    def _update_plot_after_fit(self) -> None:
        """Update plot after fitting - uses postfit residuals."""
        self._update_plot(use_postfit=True)

    def _on_fit_failed(self, error_message: str) -> None:
        """Handle fit failed signal."""
        self._set_status(f"Fit failed: {error_message}")
        # Error status already set in status bar

    def _on_fit_progress(self, progress_message: str) -> None:
        """Handle fit progress signal."""
        self._set_status(progress_message)
        # Progress status already set in status bar

    def _on_parameters_changed(self, parameter_changes: dict[str, Any]) -> None:
        """Handle parameters changed signal."""
        if hasattr(self, "results_panel"):
            self.results_panel.update_parameter_changes(parameter_changes)

    def _on_statistics_updated(self, statistics: dict[str, Any]) -> None:
        """Handle statistics updated signal."""
        if hasattr(self, "results_panel"):
            self.results_panel.update_fit_statistics(statistics)

    def _on_parameter_values_changed(self, parameter_values: dict[str, Any]) -> None:
        """Handle parameter values changed signal from model."""
        # Parameter values are displayed in the results panel via parameter changes
        # No direct UI update needed here as the parameter_panel is for selection, not display
        pass

    def _on_model_state_changed(self, state: str) -> None:
        """Handle model state changed signal from model."""
        # Model state changes are handled by the plot updates and statistics
        # No direct UI update needed here as the results panel doesn't track model state
        pass

    def _on_parameter_changed(self, parameter_name: str, is_checked: bool) -> None:
        """Handle parameter changed signal from parameter panel.

        This updates the parameter's frozen state in the PINT model:
        - is_checked = True means parameter should be fitted (not frozen)
        - is_checked = False means parameter should be frozen (not fitted)
        """
        if not self._project_controller.is_active():
            logger.warning("No active project to update parameter state")
            return

        model = self._project_controller._model
        if (
            not hasattr(model, "_pulsar")
            or not model._pulsar
            or not hasattr(model._pulsar, "model")
        ):
            logger.warning("No PINT model available to update parameter state")
            return

        try:
            # Update frozen state: checked = not frozen
            param = getattr(model._pulsar.model, parameter_name)
            param.frozen = not is_checked

            # Update both prefit and postfit models if fitted
            if model.is_fitted and hasattr(model, "_postfit_model") and model._postfit_model:
                postfit_param = getattr(model._postfit_model, parameter_name)
                postfit_param.frozen = not is_checked

            # Handle astrometric parameters that need POSEPOCH
            if is_checked and parameter_name in ["PMRA", "PMDEC", "PX"]:
                self._ensure_posepoch_for_astrometry(model)

            logger.debug(f"Updated parameter {parameter_name}: frozen={not is_checked}")

            # Mark residuals as dirty for parameter change (lazy update)
            if hasattr(self, "canvas") and hasattr(self.canvas, "_mark_residuals_dirty"):
                self.canvas._mark_residuals_dirty()
                logger.debug(f"Marked residuals dirty for parameter change: {parameter_name}")

            # Trigger plot update to reflect parameter state change
            self._update_plot_after_parameter_change()

        except AttributeError as e:
            logger.error(f"Failed to update parameter {parameter_name}: {e}")
        except Exception as e:
            logger.error(f"Unexpected error updating parameter {parameter_name}: {e}")

    def _on_component_changed(self, component_name: str, is_checked: bool) -> None:
        """Handle component changed signal from parameter panel.

        This updates all parameters in the component to match the component state.
        """
        if not self._project_controller.is_active():
            logger.warning("No active project to update component state")
            return

        model = self._project_controller._model
        if (
            not hasattr(model, "_pulsar")
            or not model._pulsar
            or not hasattr(model._pulsar, "model")
        ):
            logger.warning("No PINT model available to update component state")
            return

        try:
            # Get all parameters in this component
            component_params = []
            if hasattr(model, "get_parameter_groups"):
                parameter_groups = model.get_parameter_groups()
                component_params = parameter_groups.get(component_name, [])

            # Update all parameters in the component
            for param_name in component_params:
                param = getattr(model._pulsar.model, param_name)
                param.frozen = not is_checked

                # Update both prefit and postfit models if fitted
                if model.is_fitted and hasattr(model, "_postfit_model") and model._postfit_model:
                    postfit_param = getattr(model._postfit_model, param_name)
                    postfit_param.frozen = not is_checked

            logger.debug(
                f"Updated component {component_name}: frozen={not is_checked} for {len(component_params)} parameters"
            )

            # Mark residuals as dirty for component change (lazy update)
            if hasattr(self, "canvas") and hasattr(self.canvas, "_mark_residuals_dirty"):
                self.canvas._mark_residuals_dirty()
                logger.debug(f"Marked residuals dirty for component change: {component_name}")

            # Trigger plot update to reflect component state change
            self._update_plot_after_parameter_change()

        except Exception as e:
            logger.error(f"Unexpected error updating component {component_name}: {e}")

    def _update_plot_after_parameter_change(self) -> None:
        """Update plot after parameter change - uses lazy update pattern."""
        # Use lazy update pattern - only update if needed
        if (
            hasattr(self, "canvas")
            and hasattr(self.canvas, "_update_plot_if_needed")
            and callable(self.canvas._update_plot_if_needed)
        ):
            self.canvas._update_plot_if_needed()
        else:
            # Fallback to direct update
            self._update_plot(use_postfit=False)

    def _on_fitter_changed(self, fitter_name: str) -> None:
        """Handle fitter changed signal from options bar."""
        # Could add fitter change tracking here if needed
        pass

    def _on_subtract_mean_changed(self, subtract_mean: bool) -> None:
        """Handle subtract mean changed signal from options bar."""
        # Could add option change tracking here if needed
        pass

    def _on_random_models_changed(self, random_models: bool) -> None:
        """Handle random models changed signal from options bar."""
        # Could add option change tracking here if needed
        pass

    def _on_iterations_changed(self, iterations: int) -> None:
        """Handle iterations changed signal from options bar."""
        # Could add iteration change tracking here if needed
        pass

    def _on_residual_mode_changed(self, mode: str) -> None:
        """Handle residual mode changed signal from results panel."""
        # Could add residual mode change tracking here if needed
        pass

    def _on_log_level_changed(self, log_level: str) -> None:
        """Handle log level changed signal from status bar."""
        # Could add log level change tracking here if needed
        pass

    def _update_backend_display(self, backend: str) -> None:
        """Update the backend display in the status bar."""
        self.backend_display.setText(backend.upper())

    # ---------- Utilities ----------
    def _set_status(self, text: str) -> None:
        if self.statusBar():
            self.statusBar().showMessage(text, 5000)

    # ---------- Settings persistence ----------
    def _restore_geometry(self) -> None:
        s = QSettings()
        geo = s.value("MainWindow/geometry", QByteArray())
        state = s.value("MainWindow/state", QByteArray())
        if isinstance(geo, QByteArray) and not geo.isEmpty():
            self.restoreGeometry(geo)
        if isinstance(state, QByteArray) and not state.isEmpty():
            self.restoreState(state)

    def closeEvent(self, event: QEvent) -> None:
        s = QSettings()
        s.setValue("MainWindow/geometry", self.saveGeometry())
        s.setValue("MainWindow/state", self.saveState())
        super().closeEvent(event)  # type: ignore[arg-type]
