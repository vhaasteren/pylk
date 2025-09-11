"""Tests for Qt adapters."""

from unittest.mock import Mock, patch

from qtpy.QtCore import QObject

from pylk.gui.qt.adapters.project_controller_adapter import QtProjectControllerAdapter
from pylk.gui.qt.adapters.pulsar_model_adapter import QtPulsarModelAdapter
from pylk.gui.qt.adapters.signal_adapter import QtSignalAdapter


class TestQtSignalAdapter:
    """Test QtSignalAdapter functionality."""

    def test_initialization(self) -> None:
        """Test adapter initialization."""
        adapter = QtSignalAdapter()
        assert isinstance(adapter, QObject)
        assert adapter._signal_map is not None

    def test_signal_map_contains_expected_signals(self) -> None:
        """Test that signal map contains expected signals."""
        adapter = QtSignalAdapter()
        expected_signals = [
            "modelChanged",
            "toasChanged",
            "residualsChanged",
            "projectLoaded",
            "projectClosed",
        ]
        for signal_name in expected_signals:
            assert signal_name in adapter._signal_map

    def test_connect_and_emit(self) -> None:
        """Test connecting and emitting signals."""
        adapter = QtSignalAdapter()
        callback = Mock()

        adapter.connect("modelChanged", callback)
        adapter.emit("modelChanged", "arg1", "arg2")

        # The signal adapter emits the arguments as a tuple
        callback.assert_called_once_with(("arg1", "arg2"))

    def test_emit_without_args(self) -> None:
        """Test emitting signals without arguments."""
        adapter = QtSignalAdapter()
        callback = Mock()

        adapter.connect("projectClosed", callback)
        adapter.emit("projectClosed")

        # The signal adapter emits None when no arguments provided
        callback.assert_called_once_with(None)

    def test_disconnect(self) -> None:
        """Test disconnecting signals."""
        adapter = QtSignalAdapter()
        callback = Mock()

        adapter.connect("modelChanged", callback)
        adapter.disconnect("modelChanged", callback)
        adapter.emit("modelChanged", "arg")

        # Callback should not be called after disconnect
        callback.assert_not_called()

    def test_emit_nonexistent_signal(self) -> None:
        """Test emitting a signal that doesn't exist."""
        adapter = QtSignalAdapter()
        # Should not raise an exception
        adapter.emit("nonexistent_signal", "arg")


class TestQtPulsarModelAdapter:
    """Test QtPulsarModelAdapter functionality."""

    def test_initialization(self) -> None:
        """Test adapter initialization."""
        adapter = QtPulsarModelAdapter()
        assert isinstance(adapter, QObject)
        assert adapter.core_model is not None

    def test_properties_delegate_to_core(self) -> None:
        """Test that properties delegate to core model."""
        adapter = QtPulsarModelAdapter()
        adapter.core_model._model = "test_model"
        adapter.core_model._toas = "test_toas"
        adapter.core_model._par_path = "test.par"
        adapter.core_model._tim_path = "test.tim"

        assert adapter.model == "test_model"
        assert adapter.toas == "test_toas"
        assert adapter.par_path == "test.par"
        assert adapter.tim_path == "test.tim"

    def test_is_loaded_delegates_to_core(self) -> None:
        """Test that is_loaded delegates to core model."""
        adapter = QtPulsarModelAdapter()
        adapter.core_model._model = "test_model"
        adapter.core_model._toas = "test_toas"

        assert adapter.is_loaded

    def test_methods_delegate_to_core(self) -> None:
        """Test that methods delegate to core model."""
        adapter = QtPulsarModelAdapter()

        # Mock the core model methods
        adapter.core_model.load = Mock()
        adapter.core_model.compute_prefit_residuals = Mock(return_value={"test": "data"})
        adapter.core_model.clear = Mock()
        adapter.core_model.hash_model_params = Mock(return_value="hash123")

        # Test method calls
        adapter.load("test.par", "test.tim")
        adapter.core_model.load.assert_called_once_with("test.par", "test.tim", "auto", None)

        result = adapter.compute_prefit_residuals()
        assert result == {"test": "data"}

        adapter.clear()
        adapter.core_model.clear.assert_called_once()

        hash_result = adapter.hash_model_params()
        assert hash_result == "hash123"

    def test_signal_connections(self) -> None:
        """Test that signals are properly connected."""
        adapter = QtPulsarModelAdapter()

        # Check that the signal adapter is connected
        assert adapter._signal_adapter is not None
        assert "modelChanged" in adapter._signal_adapter._signal_map
        assert "toasChanged" in adapter._signal_adapter._signal_map
        assert "residualsChanged" in adapter._signal_adapter._signal_map


class TestQtProjectControllerAdapter:
    """Test QtProjectControllerAdapter functionality."""

    def test_initialization(self) -> None:
        """Test adapter initialization."""
        adapter = QtProjectControllerAdapter()
        assert isinstance(adapter, QObject)
        assert adapter.core_controller is not None

    def test_properties_delegate_to_core(self) -> None:
        """Test that properties delegate to core controller."""
        adapter = QtProjectControllerAdapter()
        adapter.core_controller._model = None

        assert adapter.model is None
        assert not adapter.is_project_open

    @patch("pylk.gui.qt.adapters.project_controller_adapter.ProjectController")
    def test_open_project_success(self, mock_controller_class: Mock) -> None:
        """Test successful project opening."""
        # Mock the core controller
        mock_controller = Mock()
        mock_controller.open_project.return_value = Mock()
        mock_controller_class.return_value = mock_controller

        adapter = QtProjectControllerAdapter()
        adapter._core_controller = mock_controller

        result = adapter.open_project("test.par", "test.tim")

        # Should return a QtPulsarModelAdapter
        assert isinstance(result, QtPulsarModelAdapter)
        mock_controller.open_project.assert_called_once_with("test.par", "test.tim", "auto", None)

    def test_close_project_delegates_to_core(self) -> None:
        """Test that close_project delegates to core controller."""
        adapter = QtProjectControllerAdapter()
        adapter.core_controller.close_project = Mock()

        adapter.close_project()

        adapter.core_controller.close_project.assert_called_once()

    def test_signal_connections(self) -> None:
        """Test that signals are properly connected."""
        adapter = QtProjectControllerAdapter()

        # Check that the signal adapter is connected
        assert adapter._signal_adapter is not None
        assert "projectLoaded" in adapter._signal_adapter._signal_map
        assert "projectClosed" in adapter._signal_adapter._signal_map
