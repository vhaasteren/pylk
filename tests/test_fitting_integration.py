"""Integration tests for fitting workflow GUI elements."""

from pytestqt.qtbot import QtBot

from pylk.gui.qt.widgets.fit_stats_widget import PlkFitStatsWidget
from pylk.gui.qt.widgets.fitting_controls_widget import PlkActionsWidget, PlkFittingOptionsWidget
from pylk.gui.qt.widgets.fitting_panel import PlkFittingPanel
from pylk.gui.qt.widgets.parameter_selection_widget import PlkFitBoxesWidget


class TestFittingPanelIntegration:
    """Test integration of fitting panel widgets."""

    def test_fitting_panel_initialization(self, qtbot: QtBot):
        """Test that fitting panel initializes correctly."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Check that all child widgets are created
        assert panel._parameter_widget is not None
        assert panel._actions_widget is not None
        assert panel._options_widget is not None
        assert panel._stats_widget is not None
        assert panel._tab_widget is not None

        # Check tab structure
        assert panel._tab_widget.count() == 3
        assert panel._tab_widget.tabText(0) == "Parameters"
        assert panel._tab_widget.tabText(1) == "Fitting"
        assert panel._tab_widget.tabText(2) == "Results"

    def test_signal_forwarding(self, qtbot: QtBot):
        """Test that signals are properly forwarded from child widgets."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test parameter changed signal
        with qtbot.waitSignal(panel.parameterChanged, timeout=1000):
            panel._parameter_widget.parameterChanged.emit("test_param", True)

        # Test component changed signal
        with qtbot.waitSignal(panel.componentChanged, timeout=1000):
            panel._parameter_widget.componentChanged.emit("test_comp", True)

        # Test fit requested signal
        with qtbot.waitSignal(panel.fitRequested, timeout=1000):
            panel._actions_widget.fitRequested.emit()

        # Test refit requested signal
        with qtbot.waitSignal(panel.refitRequested, timeout=1000):
            panel._actions_widget.refitRequested.emit()

    def test_parameter_selection_integration(self, qtbot: QtBot):
        """Test parameter selection widget integration."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test getting selected parameters
        selected = panel.get_selected_parameters()
        assert isinstance(selected, list)

        # Test setting model (should not crash)
        panel.set_model(None)

    def test_fitting_options_integration(self, qtbot: QtBot):
        """Test fitting options widget integration."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test getting fitting options
        options = panel.get_fitting_options()
        assert isinstance(options, dict)

        # Test setting fitting options
        test_options = {
            "fitter": "GLSFitter",
            "subtract_mean": True,
            "random_models": False,
            "iterations": 3,
            "log_level": "INFO",
        }
        panel.set_fitting_options(test_options)

        # Verify options were set
        updated_options = panel.get_fitting_options()
        assert updated_options["fitter"] == "GLSFitter"
        assert updated_options["subtract_mean"] is True

    def test_fit_state_management(self, qtbot: QtBot):
        """Test fit state management."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test setting fit state
        panel.set_fit_state(True)
        panel.set_fit_state(False)

        # Test setting fitting in progress
        panel.set_fitting_in_progress(True)
        panel.set_fitting_in_progress(False)

    def test_statistics_updates(self, qtbot: QtBot):
        """Test statistics update functionality."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test updating fit statistics
        test_stats = {
            "chi2": 1234.56,
            "rms": 0.123,
            "dof": 100,
            "reduced_chi2": 12.35,
            "ntoa": 150,
            "npar": 5,
        }
        panel.update_fit_statistics(test_stats)

        # Test updating parameter changes
        test_changes = {"F0": {"old": 100.0, "new": 101.0}, "F1": {"old": -1e-15, "new": -1.1e-15}}
        panel.update_parameter_changes(test_changes)

        # Test updating fit status
        panel.update_fit_status("Test status", False)
        panel.update_fit_status("Error status", True)

        # Test clearing statistics
        panel.clear_statistics()

    def test_residual_mode_switching(self, qtbot: QtBot):
        """Test residual mode switching functionality."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test getting residual mode
        mode = panel.get_residual_mode()
        assert mode in ["pre-fit", "post-fit"]

        # Test setting residual mode
        panel.set_residual_mode("post-fit")
        assert panel.get_residual_mode() == "post-fit"

        panel.set_residual_mode("pre-fit")
        assert panel.get_residual_mode() == "pre-fit"


class TestParameterSelectionWidget:
    """Test parameter selection widget functionality."""

    def test_parameter_widget_initialization(self, qtbot: QtBot):
        """Test that parameter widget initializes correctly."""
        widget = PlkFitBoxesWidget()
        qtbot.addWidget(widget)

        # Check that UI elements are created
        assert widget._scroll_area is not None
        assert widget._container_widget is not None
        assert widget._container_layout is not None

    def test_parameter_signals(self, qtbot: QtBot):
        """Test parameter widget signals."""
        widget = PlkFitBoxesWidget()
        qtbot.addWidget(widget)

        # Test parameter changed signal
        with qtbot.waitSignal(widget.parameterChanged, timeout=1000):
            widget.parameterChanged.emit("test_param", True)

        # Test component changed signal
        with qtbot.waitSignal(widget.componentChanged, timeout=1000):
            widget.componentChanged.emit("test_comp", True)

    def test_model_integration(self, qtbot: QtBot):
        """Test model integration."""
        widget = PlkFitBoxesWidget()
        qtbot.addWidget(widget)

        # Test setting model (should not crash)
        widget.set_model(None)

        # Test getting selected parameters
        selected = widget.get_selected_parameters()
        assert isinstance(selected, list)


class TestFittingControlsWidget:
    """Test fitting controls widget functionality."""

    def test_actions_widget_initialization(self, qtbot: QtBot):
        """Test that actions widget initializes correctly."""
        widget = PlkActionsWidget()
        qtbot.addWidget(widget)

        # Check that buttons are created
        assert widget._fit_button is not None
        assert widget._refit_button is not None
        assert widget._revert_button is not None
        assert widget._reset_button is not None

    def test_actions_signals(self, qtbot: QtBot):
        """Test actions widget signals."""
        widget = PlkActionsWidget()
        qtbot.addWidget(widget)

        # Test fit requested signal
        with qtbot.waitSignal(widget.fitRequested, timeout=1000):
            widget._fit_button.clicked.emit()

        # Test refit requested signal
        with qtbot.waitSignal(widget.refitRequested, timeout=1000):
            widget._refit_button.clicked.emit()

    def test_options_widget_initialization(self, qtbot: QtBot):
        """Test that options widget initializes correctly."""
        widget = PlkFittingOptionsWidget()
        qtbot.addWidget(widget)

        # Check that UI elements are created
        assert widget._fitter_combo is not None
        assert widget._subtract_mean_checkbox is not None
        assert widget._random_models_checkbox is not None
        assert widget._iterations_spinbox is not None

    def test_options_signals(self, qtbot: QtBot):
        """Test options widget signals."""
        widget = PlkFittingOptionsWidget()
        qtbot.addWidget(widget)

        # Test fitter changed signal
        with qtbot.waitSignal(widget.fitterChanged, timeout=1000):
            widget._fitter_combo.currentTextChanged.emit("GLSFitter")

        # Test options changed signal
        with qtbot.waitSignal(widget.optionsChanged, timeout=1000):
            widget._subtract_mean_checkbox.stateChanged.emit(2)  # Checked

    def test_fit_state_management(self, qtbot: QtBot):
        """Test fit state management."""
        widget = PlkActionsWidget()
        qtbot.addWidget(widget)

        # Test setting fit state
        widget.set_fit_state(True)
        widget.set_fit_state(False)

        # Test setting fitting in progress
        widget.set_fitting_in_progress(True)
        widget.set_fitting_in_progress(False)


class TestFitStatsWidget:
    """Test fit statistics widget functionality."""

    def test_stats_widget_initialization(self, qtbot: QtBot):
        """Test that stats widget initializes correctly."""
        widget = PlkFitStatsWidget()
        qtbot.addWidget(widget)

        # Check that UI elements are created
        assert widget._residual_switch is not None
        assert widget._stats_group is not None
        assert widget._changes_group is not None
        assert widget._status_group is not None

    def test_residual_switch_signals(self, qtbot: QtBot):
        """Test residual switch signals."""
        widget = PlkFitStatsWidget()
        qtbot.addWidget(widget)

        # Test residual mode changed signal
        with qtbot.waitSignal(widget.residualModeChanged, timeout=1000):
            widget._residual_switch.residualModeChanged.emit("post-fit")

    def test_statistics_updates(self, qtbot: QtBot):
        """Test statistics update functionality."""
        widget = PlkFitStatsWidget()
        qtbot.addWidget(widget)

        # Test updating fit statistics
        test_stats = {
            "chi2": 1234.56,
            "rms": 0.123,
            "dof": 100,
            "reduced_chi2": 12.35,
            "ntoa": 150,
            "npar": 5,
        }
        widget.update_fit_statistics(test_stats)

        # Test updating parameter changes
        test_changes = {"F0": {"old": 100.0, "new": 101.0}, "F1": {"old": -1e-15, "new": -1.1e-15}}
        widget.update_parameter_changes(test_changes)

        # Test updating fit status
        widget.update_fit_status("Test status", False)
        widget.update_fit_status("Error status", True)

        # Test clearing statistics
        widget.clear_statistics()

    def test_residual_mode_switching(self, qtbot: QtBot):
        """Test residual mode switching."""
        widget = PlkFitStatsWidget()
        qtbot.addWidget(widget)

        # Test getting residual mode
        mode = widget.get_residual_mode()
        assert mode in ["pre-fit", "post-fit"]

        # Test setting residual mode
        widget.set_residual_mode("post-fit")
        assert widget.get_residual_mode() == "post-fit"

        widget.set_residual_mode("pre-fit")
        assert widget.get_residual_mode() == "pre-fit"


class TestFittingWorkflowIntegration:
    """Test complete fitting workflow integration."""

    def test_end_to_end_fitting_workflow(self, qtbot: QtBot):
        """Test complete end-to-end fitting workflow."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test workflow steps
        # 1. Set model
        panel.set_model(None)

        # 2. Configure fitting options
        options = {
            "fitter": "GLSFitter",
            "subtract_mean": True,
            "random_models": False,
            "iterations": 3,
            "log_level": "INFO",
        }
        panel.set_fitting_options(options)

        # 3. Set fit state
        panel.set_fit_state(True)

        # 4. Update statistics
        stats = {
            "chi2": 1234.56,
            "rms": 0.123,
            "dof": 100,
            "reduced_chi2": 12.35,
            "ntoa": 150,
            "npar": 5,
        }
        panel.update_fit_statistics(stats)

        # 5. Update parameter changes
        changes = {"F0": {"old": 100.0, "new": 101.0}, "F1": {"old": -1e-15, "new": -1.1e-15}}
        panel.update_parameter_changes(changes)

        # 6. Update status
        panel.update_fit_status("Fit completed successfully", False)

        # 7. Clear statistics
        panel.clear_statistics()

        # All operations should complete without errors
        assert True

    def test_error_handling(self, qtbot: QtBot):
        """Test error handling in fitting workflow."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test error status updates
        panel.update_fit_status("Fitting failed: Test error", True)

        # Test with invalid data
        panel.update_fit_statistics({})
        panel.update_parameter_changes({})

        # Should not crash
        assert True

    def test_signal_chain_integration(self, qtbot: QtBot):
        """Test signal chain integration between widgets."""
        panel = PlkFittingPanel()
        qtbot.addWidget(panel)

        # Test that signals flow through the chain
        # This is a basic test - in a real scenario, we would test
        # that parameter changes trigger appropriate updates

        # Test parameter change signal
        with qtbot.waitSignal(panel.parameterChanged, timeout=1000):
            panel._parameter_widget.parameterChanged.emit("test_param", True)

        # Test fit requested signal
        with qtbot.waitSignal(panel.fitRequested, timeout=1000):
            panel._actions_widget.fitRequested.emit()

        # Test residual mode change signal
        with qtbot.waitSignal(panel.residualModeChanged, timeout=1000):
            panel._stats_widget.residualModeChanged.emit("post-fit")
