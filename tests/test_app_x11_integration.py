"""Tests for X11 integration in app.py."""

from unittest.mock import patch

from pylk.app import _ensure_gui_environment


class TestEnsureGuiEnvironment:
    """Test GUI environment checking in app.py."""

    @patch("pylk.app.check_x11_forwarding")
    def test_ensure_gui_environment_x11_working(self, mock_check):
        """Test when X11 forwarding is working."""
        mock_check.return_value = True

        result = _ensure_gui_environment()

        assert result is True
        mock_check.assert_called_once()

    @patch("pylk.app.check_x11_forwarding")
    @patch("pylk.app.diagnose_x11_issues")
    @patch("pylk.app.handle_x11_fix_interaction")
    def test_ensure_gui_environment_x11_broken_fix_success(
        self, mock_handle, mock_diagnose, mock_check
    ):
        """Test when X11 is broken but fix succeeds."""
        mock_check.return_value = False
        mock_diagnose.return_value = {
            "issues": ["X11 forwarding is not working"],
            "recommendations": ["Run 'xhost +localhost' on your host machine"],
        }
        mock_handle.return_value = True

        with patch("builtins.print") as mock_print:
            result = _ensure_gui_environment()

        assert result is True
        mock_check.assert_called_once()
        mock_diagnose.assert_called_once()
        mock_handle.assert_called_once()
        mock_print.assert_any_call("🔧 Detecting X11 forwarding issues...")

    @patch("pylk.app.check_x11_forwarding")
    @patch("pylk.app.diagnose_x11_issues")
    @patch("pylk.app.handle_x11_fix_interaction")
    def test_ensure_gui_environment_x11_broken_fix_failed(
        self, mock_handle, mock_diagnose, mock_check
    ):
        """Test when X11 is broken and fix fails."""
        mock_check.return_value = False
        mock_diagnose.return_value = {
            "issues": ["X11 forwarding is not working"],
            "recommendations": ["Run 'xhost +localhost' on your host machine"],
        }
        mock_handle.return_value = False

        with patch("builtins.print") as mock_print:
            result = _ensure_gui_environment()

        assert result is False
        mock_check.assert_called_once()
        mock_diagnose.assert_called_once()
        mock_handle.assert_called_once()
        mock_print.assert_any_call("\n❌ X11 forwarding could not be fixed automatically.")

    @patch("pylk.app.check_x11_forwarding")
    @patch("pylk.app.diagnose_x11_issues")
    @patch("pylk.app.handle_x11_fix_interaction")
    def test_ensure_gui_environment_x11_broken_no_issues(
        self, mock_handle, mock_diagnose, mock_check
    ):
        """Test when X11 is broken but no specific issues found."""
        mock_check.return_value = False
        mock_diagnose.return_value = {"issues": [], "recommendations": []}
        mock_handle.return_value = True

        with patch("builtins.print") as mock_print:
            result = _ensure_gui_environment()

        assert result is True
        mock_check.assert_called_once()
        mock_diagnose.assert_called_once()
        mock_handle.assert_called_once()
        # Should not print issues/recommendations when empty
        printed_output = "".join(call[0][0] for call in mock_print.call_args_list)
        assert "Issues found:" not in printed_output
        assert "Recommendations:" not in printed_output
