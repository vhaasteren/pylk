"""Tests for core ProjectController."""

from unittest.mock import Mock, patch

import pytest

from pylk.core.controllers.project import ProjectController
from pylk.core.interfaces.signal_interface import SignalInterface
from pylk.core.models.pulsar import PulsarModel


class MockSignalHandler(SignalInterface):
    """Mock signal handler for testing."""

    def __init__(self) -> None:
        self.signals: list[tuple[str, tuple]] = []

    def connect(self, signal_name: str, callback: object) -> None:
        """Mock connect method."""
        pass

    def disconnect(self, signal_name: str, callback: object) -> None:
        """Mock disconnect method."""
        pass

    def emit(self, signal_name: str, *args: object) -> None:
        """Mock emit method."""
        self.signals.append((signal_name, args))


class TestCoreProjectController:
    """Test core ProjectController functionality."""

    def test_initialization(self) -> None:
        """Test controller initialization."""
        controller = ProjectController()
        assert not controller.is_active()
        assert not controller.is_project_open()
        assert controller.model is None

    def test_initialization_with_signal_handler(self) -> None:
        """Test controller initialization with signal handler."""
        signal_handler = MockSignalHandler()
        controller = ProjectController(signal_handler)
        assert controller._signal_handler is signal_handler

    def test_get_state(self) -> None:
        """Test getting controller state."""
        controller = ProjectController()
        state = controller.get_state()

        assert "model" in state
        assert "is_active" in state
        assert "is_project_open" in state
        assert state["model"] is None
        assert state["is_active"] is False
        assert state["is_project_open"] is False

    def test_close_project_no_model(self) -> None:
        """Test closing project when no model is loaded."""
        controller = ProjectController()
        # Should not raise any exceptions
        controller.close_project()
        assert controller.model is None

    def test_close_project_with_model(self) -> None:
        """Test closing project when model is loaded."""
        controller = ProjectController()
        # Set a dummy model
        controller._model = Mock(spec=PulsarModel)
        controller._model.is_loaded.return_value = True

        controller.close_project()

        assert controller.model is None
        assert not controller.is_active()

    def test_close_project_emits_signal(self) -> None:
        """Test that closing project emits signal."""
        signal_handler = MockSignalHandler()
        controller = ProjectController(signal_handler)
        controller._model = Mock(spec=PulsarModel)

        controller.close_project()

        signal_names = [signal[0] for signal in signal_handler.signals]
        assert "projectClosed" in signal_names

    def test_reset(self) -> None:
        """Test resetting controller."""
        controller = ProjectController()
        controller._model = Mock(spec=PulsarModel)

        controller.reset()

        assert controller.model is None
        assert not controller.is_active()

    @patch("pylk.core.controllers.project.PulsarModel")
    def test_open_project_success(self, mock_pulsar_model_class: Mock) -> None:
        """Test successful project opening."""
        # Mock the PulsarModel instance
        mock_model = Mock(spec=PulsarModel)
        mock_model.is_loaded.return_value = True
        mock_pulsar_model_class.return_value = mock_model

        signal_handler = MockSignalHandler()
        controller = ProjectController(signal_handler)

        result = controller.open_project("test.par", "test.tim")

        assert result is mock_model
        assert controller.model is mock_model
        assert controller.is_active()
        assert controller.is_project_open()

        # Verify PulsarModel was created with signal handler
        mock_pulsar_model_class.assert_called_once_with(signal_handler)

        # Verify load was called
        mock_model.load.assert_called_once_with("test.par", "test.tim", "auto", None)

        # Check that signal was emitted
        signal_names = [signal[0] for signal in signal_handler.signals]
        assert "projectLoaded" in signal_names

    @patch("pylk.core.controllers.project.PulsarModel")
    def test_open_project_with_parameters(self, mock_pulsar_model_class: Mock) -> None:
        """Test opening project with custom parameters."""
        mock_model = Mock(spec=PulsarModel)
        mock_model.is_loaded.return_value = True
        mock_pulsar_model_class.return_value = mock_model

        controller = ProjectController()
        controller.open_project("test.par", "test.tim", "GLSFitter", "DE405")

        # Verify load was called with custom parameters
        mock_model.load.assert_called_once_with("test.par", "test.tim", "GLSFitter", "DE405")

    @patch("pylk.core.controllers.project.PulsarModel")
    def test_open_project_load_failure(self, mock_pulsar_model_class: Mock) -> None:
        """Test project opening when load fails."""
        mock_model = Mock(spec=PulsarModel)
        mock_model.load.side_effect = Exception("Load failed")
        mock_model.is_loaded.return_value = False  # Model is not loaded after failure
        mock_pulsar_model_class.return_value = mock_model

        controller = ProjectController()

        with pytest.raises(Exception, match="Load failed"):
            controller.open_project("test.par", "test.tim")

        # Model should still exist but not be loaded
        assert controller.model is mock_model
        assert not controller.is_active()

    @patch("pylk.core.controllers.project.PulsarModel")
    def test_open_project_closes_existing(self, mock_pulsar_model_class: Mock) -> None:
        """Test that opening new project closes existing one."""
        # First model
        mock_model1 = Mock(spec=PulsarModel)
        mock_model1.is_loaded.return_value = True
        mock_pulsar_model_class.return_value = mock_model1

        controller = ProjectController()
        controller.open_project("test1.par", "test1.tim")

        # Second model
        mock_model2 = Mock(spec=PulsarModel)
        mock_model2.is_loaded.return_value = True
        mock_pulsar_model_class.return_value = mock_model2

        controller.open_project("test2.par", "test2.tim")

        # First model should have been cleared
        mock_model1.clear.assert_called_once()

        # Second model should be current
        assert controller.model is mock_model2
