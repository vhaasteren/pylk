"""Tests for X11 detection functionality."""

import os
import subprocess
from unittest.mock import Mock, mock_open, patch

from pylk.core.x11_detection import (
    _check_cgroup_container,
    check_x11_forwarding,
    check_xhost_permission,
    diagnose_x11_issues,
    is_containerized_environment,
)


class TestContainerDetection:
    """Test containerized environment detection."""

    def test_is_containerized_docker_env(self):
        """Test detection via /.dockerenv file."""
        with patch("os.path.exists") as mock_exists:
            mock_exists.return_value = True
            assert is_containerized_environment() is True

    def test_is_containerized_kubernetes_env(self):
        """Test detection via Kubernetes environment variable."""
        with patch.dict(os.environ, {"KUBERNETES_SERVICE_HOST": "10.0.0.1"}):
            assert is_containerized_environment() is True

    def test_is_containerized_container_env(self):
        """Test detection via CONTAINER environment variable."""
        with patch.dict(os.environ, {"CONTAINER": "docker"}):
            assert is_containerized_environment() is True

    def test_is_containerized_devcontainer_env(self):
        """Test detection via REMOTE_CONTAINERS environment variable."""
        with patch.dict(os.environ, {"REMOTE_CONTAINERS": "true"}):
            assert is_containerized_environment() is True

    def test_is_containerized_cgroup(self):
        """Test detection via cgroup inspection."""
        with patch("builtins.open", mock_open(read_data="docker:123:456")):
            assert _check_cgroup_container() is True

    def test_is_not_containerized(self):
        """Test detection when not in container."""
        with (
            patch("os.path.exists", return_value=False),
            patch.dict(os.environ, {}, clear=True),
            patch("builtins.open", side_effect=FileNotFoundError),
        ):
            assert is_containerized_environment() is False


class TestX11Forwarding:
    """Test X11 forwarding detection."""

    @patch("pylk.core.x11_detection.is_containerized_environment")
    def test_check_x11_forwarding_not_containerized(self, mock_container):
        """Test X11 check when not in container."""
        mock_container.return_value = False
        assert check_x11_forwarding() is True

    @patch("pylk.core.x11_detection.is_containerized_environment")
    def test_check_x11_forwarding_no_display(self, mock_container):
        """Test X11 check when DISPLAY not set."""
        mock_container.return_value = True
        with patch.dict(os.environ, {}, clear=True):
            assert check_x11_forwarding() is False

    @patch("pylk.core.x11_detection.is_containerized_environment")
    @patch("subprocess.run")
    def test_check_x11_forwarding_success(self, mock_run, mock_container):
        """Test successful X11 forwarding detection."""
        mock_container.return_value = True
        mock_run.return_value = Mock(returncode=0)

        with patch.dict(os.environ, {"DISPLAY": ":0"}):
            assert check_x11_forwarding() is True

    @patch("pylk.core.x11_detection.is_containerized_environment")
    @patch("subprocess.run")
    def test_check_x11_forwarding_failure(self, mock_run, mock_container):
        """Test failed X11 forwarding detection."""
        mock_container.return_value = True
        mock_run.return_value = Mock(returncode=1)

        with patch.dict(os.environ, {"DISPLAY": ":0"}):
            assert check_x11_forwarding() is False

    @patch("pylk.core.x11_detection.is_containerized_environment")
    @patch("subprocess.run")
    def test_check_x11_forwarding_timeout(self, mock_run, mock_container):
        """Test X11 forwarding detection timeout."""
        mock_container.return_value = True
        mock_run.side_effect = subprocess.TimeoutExpired("xset", 5)

        with patch.dict(os.environ, {"DISPLAY": ":0"}):
            assert check_x11_forwarding() is False


class TestXHostPermission:
    """Test xhost permission detection."""

    @patch("pylk.core.x11_detection.is_containerized_environment")
    def test_check_xhost_permission_not_containerized(self, mock_container):
        """Test xhost check when not in container."""
        mock_container.return_value = False
        assert check_xhost_permission() is True

    @patch("pylk.core.x11_detection.is_containerized_environment")
    @patch("subprocess.run")
    def test_check_xhost_permission_success(self, mock_run, mock_container):
        """Test successful xhost permission detection."""
        mock_container.return_value = True
        mock_run.return_value = Mock(returncode=0, stdout="localhost")

        assert check_xhost_permission() is True

    @patch("pylk.core.x11_detection.is_containerized_environment")
    @patch("subprocess.run")
    def test_check_xhost_permission_no_localhost(self, mock_run, mock_container):
        """Test xhost permission detection when localhost not allowed."""
        mock_container.return_value = True
        mock_run.return_value = Mock(returncode=0, stdout="access control enabled")

        assert check_xhost_permission() is False

    @patch("pylk.core.x11_detection.is_containerized_environment")
    @patch("subprocess.run")
    def test_check_xhost_permission_failure(self, mock_run, mock_container):
        """Test xhost permission detection failure."""
        mock_container.return_value = True
        mock_run.return_value = Mock(returncode=1)

        assert check_xhost_permission() is False


class TestDiagnosis:
    """Test X11 issue diagnosis."""

    @patch("pylk.core.x11_detection.is_containerized_environment")
    def test_diagnose_x11_issues_not_containerized(self, mock_container):
        """Test diagnosis when not in container."""
        mock_container.return_value = False

        result = diagnose_x11_issues()

        assert result["is_containerized"] is False
        assert result["x11_working"] is True
        assert result["xhost_permission"] is True
        assert len(result["issues"]) == 0

    @patch("pylk.core.x11_detection.is_containerized_environment")
    @patch("pylk.core.x11_detection.check_x11_forwarding")
    @patch("pylk.core.x11_detection.check_xhost_permission")
    def test_diagnose_x11_issues_containerized_working(self, mock_xhost, mock_x11, mock_container):
        """Test diagnosis when in container and X11 is working."""
        mock_container.return_value = True
        mock_x11.return_value = True
        mock_xhost.return_value = True

        with patch.dict(os.environ, {"DISPLAY": ":0"}):
            result = diagnose_x11_issues()

        assert result["is_containerized"] is True
        assert result["display_set"] is True
        assert result["x11_working"] is True
        assert result["xhost_permission"] is True
        assert len(result["issues"]) == 0

    @patch("pylk.core.x11_detection.is_containerized_environment")
    @patch("pylk.core.x11_detection.check_x11_forwarding")
    @patch("pylk.core.x11_detection.check_xhost_permission")
    def test_diagnose_x11_issues_containerized_broken(self, mock_xhost, mock_x11, mock_container):
        """Test diagnosis when in container and X11 is broken."""
        mock_container.return_value = True
        mock_x11.return_value = False
        mock_xhost.return_value = False

        with patch.dict(os.environ, {}, clear=True):
            result = diagnose_x11_issues()

        assert result["is_containerized"] is True
        assert result["display_set"] is False
        assert result["x11_working"] is False
        assert result["xhost_permission"] is False
        assert len(result["issues"]) > 0
        assert len(result["recommendations"]) > 0
