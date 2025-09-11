"""Tests for user interaction functionality."""

import subprocess
from unittest.mock import Mock, patch

from pylk.core.user_interaction import (
    execute_xhost_fix,
    handle_x11_fix_interaction,
    prompt_x11_fix,
    show_fix_failed_message,
    show_x11_error_message,
)


class TestShowMessages:
    """Test message display functions."""

    def test_show_x11_error_message(self, capsys):
        """Test X11 error message display."""
        show_x11_error_message()
        captured = capsys.readouterr()

        assert "X11 Forwarding Issue Detected" in captured.out
        assert "Would you like to attempt to fix this automatically? [y/N]" in captured.out

    def test_show_fix_failed_message(self, capsys):
        """Test fix failed message display."""
        show_fix_failed_message()
        captured = capsys.readouterr()

        assert "Failed to enable X11 forwarding automatically" in captured.out
        assert "xhost +localhost" in captured.out


class TestPromptX11Fix:
    """Test X11 fix prompting."""

    @patch("builtins.input")
    def test_prompt_x11_fix_yes(self, mock_input):
        """Test user responds with yes."""
        mock_input.return_value = "y"
        assert prompt_x11_fix() is True

    @patch("builtins.input")
    def test_prompt_x11_fix_yes_uppercase(self, mock_input):
        """Test user responds with YES."""
        mock_input.return_value = "YES"
        assert prompt_x11_fix() is True

    @patch("builtins.input")
    def test_prompt_x11_fix_no(self, mock_input):
        """Test user responds with no."""
        mock_input.return_value = "n"
        assert prompt_x11_fix() is False

    @patch("builtins.input")
    def test_prompt_x11_fix_no_uppercase(self, mock_input):
        """Test user responds with NO."""
        mock_input.return_value = "NO"
        assert prompt_x11_fix() is False

    @patch("builtins.input")
    def test_prompt_x11_fix_empty_default(self, mock_input):
        """Test user responds with empty string (defaults to no)."""
        mock_input.return_value = ""
        assert prompt_x11_fix() is False

    @patch("builtins.input")
    def test_prompt_x11_fix_invalid_then_valid(self, mock_input):
        """Test user responds with invalid input then valid."""
        mock_input.side_effect = ["invalid", "y"]

        with patch("builtins.print") as mock_print:
            result = prompt_x11_fix()

        assert result is True
        mock_print.assert_called_with("Please enter 'y' for yes or 'n' for no: ", end="")

    @patch("builtins.input")
    def test_prompt_x11_fix_keyboard_interrupt(self, mock_input):
        """Test user interrupts with Ctrl+C."""
        mock_input.side_effect = KeyboardInterrupt()

        with patch("builtins.print") as mock_print:
            result = prompt_x11_fix()

        assert result is False
        mock_print.assert_called_with("\nOperation cancelled.")


class TestExecuteXhostFix:
    """Test xhost fix execution."""

    @patch("subprocess.run")
    def test_execute_xhost_fix_success(self, mock_run):
        """Test successful xhost fix execution."""
        mock_run.return_value = Mock(returncode=0, stderr="")

        with patch("builtins.print") as mock_print:
            result = execute_xhost_fix()

        assert result is True
        mock_run.assert_called_once_with(
            ["xhost", "+localhost"], capture_output=True, text=True, timeout=10, check=False
        )
        mock_print.assert_any_call("✅ X11 forwarding enabled successfully!")

    @patch("subprocess.run")
    def test_execute_xhost_fix_failure(self, mock_run):
        """Test failed xhost fix execution."""
        mock_run.return_value = Mock(returncode=1, stderr="Permission denied")

        with patch("builtins.print") as mock_print:
            result = execute_xhost_fix()

        assert result is False
        mock_print.assert_any_call("❌ Failed to enable X11 forwarding automatically.")
        mock_print.assert_any_call("Error: Permission denied")

    @patch("subprocess.run")
    def test_execute_xhost_fix_timeout(self, mock_run):
        """Test xhost fix execution timeout."""
        mock_run.side_effect = subprocess.TimeoutExpired("xhost", 10)

        with patch("builtins.print") as mock_print:
            result = execute_xhost_fix()

        assert result is False
        mock_print.assert_any_call("❌ Timeout while enabling X11 forwarding")

    @patch("subprocess.run")
    def test_execute_xhost_fix_file_not_found(self, mock_run):
        """Test xhost fix execution when command not found."""
        mock_run.side_effect = FileNotFoundError()

        with patch("builtins.print") as mock_print:
            result = execute_xhost_fix()

        assert result is False
        mock_print.assert_any_call("❌ xhost command not found (not in container?)")

    @patch("subprocess.run")
    def test_execute_xhost_fix_unexpected_error(self, mock_run):
        """Test xhost fix execution with unexpected error."""
        mock_run.side_effect = Exception("Unexpected error")

        with patch("builtins.print") as mock_print:
            result = execute_xhost_fix()

        assert result is False
        mock_print.assert_any_call("❌ Unexpected error: Unexpected error")


class TestHandleX11FixInteraction:
    """Test complete X11 fix interaction flow."""

    @patch("pylk.core.user_interaction.prompt_x11_fix")
    @patch("pylk.core.user_interaction.execute_xhost_fix")
    def test_handle_x11_fix_user_declines(self, mock_execute, mock_prompt):
        """Test when user declines the fix."""
        mock_prompt.return_value = False

        with patch("builtins.print") as mock_print:
            result = handle_x11_fix_interaction()

        assert result is True
        mock_execute.assert_not_called()
        mock_print.assert_called_with(
            "Skipping automatic fix. You may need to run 'xhost +localhost' manually."
        )

    @patch("pylk.core.user_interaction.prompt_x11_fix")
    @patch("pylk.core.user_interaction.execute_xhost_fix")
    def test_handle_x11_fix_success(self, mock_execute, mock_prompt):
        """Test successful fix interaction."""
        mock_prompt.return_value = True
        mock_execute.return_value = True

        result = handle_x11_fix_interaction()

        assert result is True
        mock_prompt.assert_called_once()
        mock_execute.assert_called_once()

    @patch("pylk.core.user_interaction.prompt_x11_fix")
    @patch("pylk.core.user_interaction.execute_xhost_fix")
    @patch("pylk.core.user_interaction.show_fix_failed_message")
    def test_handle_x11_fix_failure(self, mock_show_failed, mock_execute, mock_prompt):
        """Test failed fix interaction."""
        mock_prompt.return_value = True
        mock_execute.return_value = False

        result = handle_x11_fix_interaction()

        assert result is False
        mock_prompt.assert_called_once()
        mock_execute.assert_called_once()
        mock_show_failed.assert_called_once()
