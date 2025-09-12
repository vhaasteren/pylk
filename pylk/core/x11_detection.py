"""X11 forwarding detection utilities for containerized environments."""

from __future__ import annotations

import os
import subprocess
from typing import Any

from .logging_config import get_logger

logger = get_logger(__name__)


def is_containerized_environment() -> bool:
    """Check if running in a containerized environment.

    Returns:
        True if running in Docker/container, False otherwise
    """
    # Check for common container indicators
    container_indicators = [
        # Docker
        os.path.exists("/.dockerenv"),
        # Kubernetes
        os.environ.get("KUBERNETES_SERVICE_HOST"),
        # Container runtime
        os.environ.get("CONTAINER"),
        # Devcontainer
        os.environ.get("REMOTE_CONTAINERS"),
        # Check if we're in a container by looking for cgroup
        _check_cgroup_container(),
    ]

    return any(container_indicators)


def _check_cgroup_container() -> bool:
    """Check if running in container by examining cgroup."""
    try:
        with open("/proc/1/cgroup", "r") as f:
            content = f.read()
            # Docker containers typically have 'docker' in cgroup
            return "docker" in content or "containerd" in content
    except (FileNotFoundError, PermissionError):
        return False


def check_x11_forwarding() -> bool:
    """Check if X11 forwarding is working from within the container.

    Returns:
        True if X11 forwarding is working, False otherwise
    """
    # Only check in containerized environments
    if not is_containerized_environment():
        logger.debug("Not in containerized environment, skipping X11 check")
        return True

    # Check if DISPLAY is set
    display = os.environ.get("DISPLAY")
    if not display:
        logger.debug("DISPLAY environment variable not set")
        return False

    # Try to create a simple X11 connection
    try:
        result = subprocess.run(
            ["xset", "q"], capture_output=True, timeout=5, env=os.environ, text=True
        )

        if result.returncode == 0:
            logger.debug("X11 forwarding is working")
            return True
        else:
            logger.debug(f"X11 test failed with return code {result.returncode}")
            return False

    except subprocess.TimeoutExpired:
        logger.debug("X11 test timed out")
        return False
    except FileNotFoundError:
        logger.debug("xset command not found")
        return False
    except Exception as e:
        logger.debug(f"X11 test failed with exception: {e}")
        return False


def check_xhost_permission() -> bool:
    """Check if localhost is allowed to connect to X11.

    Returns:
        True if localhost has permission, False otherwise
    """
    # Only check in containerized environments
    if not is_containerized_environment():
        logger.debug("Not in containerized environment, skipping xhost check")
        return True

    try:
        result = subprocess.run(
            ["xhost"], capture_output=True, text=True, timeout=5, env=os.environ
        )

        if result.returncode == 0:
            # Check if localhost is in the output
            output = result.stdout.lower()
            return "localhost" in output or "local:" in output
        else:
            logger.debug(f"xhost command failed with return code {result.returncode}")
            return False

    except subprocess.TimeoutExpired:
        logger.debug("xhost command timed out")
        return False
    except FileNotFoundError:
        logger.debug("xhost command not found")
        return False
    except Exception as e:
        logger.debug(f"xhost check failed with exception: {e}")
        return False


def diagnose_x11_issues() -> dict[str, Any]:
    """Diagnose X11 forwarding issues and return detailed information.

    Returns:
        Dictionary with diagnosis results and recommendations
    """
    diagnosis = {
        "is_containerized": is_containerized_environment(),
        "display_set": bool(os.environ.get("DISPLAY")),
        "x11_working": False,
        "xhost_permission": False,
        "issues": [],
        "recommendations": [],
    }

    # Check if we're in a container
    if not diagnosis["is_containerized"]:
        diagnosis["x11_working"] = True
        diagnosis["xhost_permission"] = True
        diagnosis["recommendations"].append(
            "Not in containerized environment, X11 should work normally"
        )
        return diagnosis

    # Check DISPLAY variable
    if not diagnosis["display_set"]:
        diagnosis["issues"].append("DISPLAY environment variable not set")
        diagnosis["recommendations"].append("Ensure DISPLAY is set in your container configuration")

    # Check X11 forwarding
    diagnosis["x11_working"] = check_x11_forwarding()
    if not diagnosis["x11_working"]:
        diagnosis["issues"].append("X11 forwarding is not working")
        diagnosis["recommendations"].append("Run 'xhost +localhost' on your host machine")

    # Check xhost permissions
    diagnosis["xhost_permission"] = check_xhost_permission()
    if not diagnosis["xhost_permission"]:
        diagnosis["issues"].append("localhost does not have X11 permission")
        diagnosis["recommendations"].append("Run 'xhost +localhost' on your host machine")

    return diagnosis
