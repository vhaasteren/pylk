"""User interaction utilities for terminal-based prompts and fixes."""

from __future__ import annotations

import subprocess

from .logging_config import get_logger

logger = get_logger(__name__)


def show_x11_error_message() -> None:
    """Display helpful error message with instructions."""
    print("\n" + "=" * 60)
    print("⚠️  X11 Forwarding Issue Detected")
    print("=" * 60)
    print()
    print("The GUI cannot be displayed because X11 forwarding is not properly configured.")
    print("This is common in Docker containers after a reboot.")
    print()
    print("Would you like to attempt to fix this automatically? [y/N]")


def prompt_x11_fix() -> bool:
    """Prompt user to fix X11 forwarding with [y/N] input.

    Returns:
        True if user wants to attempt fix, False otherwise
    """
    show_x11_error_message()

    while True:
        try:
            response = input().strip().lower()

            # Default to 'N' for security
            if not response:
                return False

            if response in ("y", "yes"):
                return True
            elif response in ("n", "no"):
                return False
            else:
                print("Please enter 'y' for yes or 'n' for no: ", end="")

        except (EOFError, KeyboardInterrupt):
            print("\nOperation cancelled.")
            return False


def execute_xhost_fix() -> bool:
    """Execute xhost +localhost command with error handling.

    Returns:
        True if fix was successful, False otherwise
    """
    try:
        print("Attempting to fix X11 forwarding...")

        result = subprocess.run(
            ["xhost", "+localhost"], capture_output=True, text=True, timeout=10, check=False
        )

        if result.returncode == 0:
            print("✅ X11 forwarding enabled successfully!")
            print("Starting GUI application...")
            return True
        else:
            print("❌ Failed to enable X11 forwarding automatically.")
            print(f"Error: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print("❌ Timeout while enabling X11 forwarding")
        return False
    except FileNotFoundError:
        print("❌ xhost command not found (not in container?)")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def show_fix_failed_message() -> None:
    """Display message when automatic fix fails."""
    print("\n" + "=" * 60)
    print("❌ Failed to enable X11 forwarding automatically.")
    print("=" * 60)
    print()
    print("Please run this command on your host machine:")
    print("   xhost +localhost")
    print()
    print("Then restart the application.")
    print()


def handle_x11_fix_interaction() -> bool:
    """Handle the complete X11 fix interaction flow.

    Returns:
        True if fix was successful or user declined, False if fix failed
    """
    if not prompt_x11_fix():
        print("Skipping automatic fix. You may need to run 'xhost +localhost' manually.")
        return True

    if execute_xhost_fix():
        return True
    else:
        show_fix_failed_message()
        return False
