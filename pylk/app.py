# pylk/app.py
from __future__ import annotations

import argparse
import os
import sys
import traceback
from typing import Any

from qtpy.QtCore import QCoreApplication, Qt
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QApplication, QMessageBox

from .core.logging_config import configure_logging
from .core.user_interaction import handle_x11_fix_interaction
from .core.x11_detection import check_x11_forwarding, diagnose_x11_issues
from .gui.factory import GuiFactory


def _install_excepthook() -> None:
    def handle_exception(exc_type: type[BaseException], exc: BaseException, tb: Any) -> None:
        traceback.print_exception(exc_type, exc, tb)
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle("Unexpected Error")
        msg.setText("An unexpected error occurred.")
        msg.setInformativeText(str(exc))
        msg.setDetailedText("".join(traceback.format_exception(exc_type, exc, tb)))
        msg.exec()

    sys.excepthook = handle_exception


def _set_qt_attribute(name: str, enable: bool = True) -> None:
    """
    Set a Qt application attribute in a way that works on both Qt5 and Qt6.

    In Qt5, attributes live directly on Qt (e.g., Qt.AA_EnableHighDpiScaling).
    In Qt6, they live under Qt.ApplicationAttribute (e.g.,
    Qt.ApplicationAttribute.AA_EnableHighDpiScaling).
    """
    try:
        attr_ns = getattr(Qt, "ApplicationAttribute", Qt)
        attr = getattr(attr_ns, name)
        QCoreApplication.setAttribute(attr, enable)
    except Exception:
        # Attribute may be missing on some platforms/Qt versions; ignore.
        pass


def _configure_qt() -> None:
    # Environment for X11 inside a devcontainer
    os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
    os.environ.setdefault("QT_X11_NO_MITSHM", "1")

    # HiDPI handling:
    # - On Qt6 these are mostly defaults, but harmless to set if present.
    # - On Qt5 they are important to enable before QApplication is created.
    _set_qt_attribute("AA_EnableHighDpiScaling", True)
    _set_qt_attribute("AA_UseHighDpiPixmaps", True)

    # For Qt6, optionally make DPI rounding policy less surprising.
    try:
        policy_enum = getattr(Qt, "HighDpiScaleFactorRoundingPolicy", None)
        if policy_enum is not None:
            from qtpy.QtGui import QGuiApplication

            QGuiApplication.setHighDpiScaleFactorRoundingPolicy(policy_enum.PassThrough)
    except Exception:
        pass


def _ensure_gui_environment() -> bool:
    """Ensure GUI environment is properly configured.

    Returns:
        True if GUI can proceed, False if should exit
    """
    # Check if X11 forwarding is working
    if not check_x11_forwarding():
        print("🔧 Detecting X11 forwarding issues...")

        # Show diagnosis information
        diagnosis = diagnose_x11_issues()
        if diagnosis["issues"]:
            print(f"Issues found: {', '.join(diagnosis['issues'])}")
            print(f"Recommendations: {', '.join(diagnosis['recommendations'])}")

        # Try to handle the fix interactively
        if not handle_x11_fix_interaction():
            print("\n❌ X11 forwarding could not be fixed automatically.")
            print("Please run 'xhost +localhost' on your host machine and restart the application.")
            return False

    return True


def _parse_arguments(argv: list[str]) -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Pylk - PINT GUI")
    parser.add_argument(
        "--gui",
        choices=GuiFactory.get_supported_frameworks(),
        default="qt",
        help="GUI framework to use (default: qt)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="Pylk 0.1.0",  # This should be imported from __version__
    )
    parser.add_argument(
        "--testpulsar",
        action="store_true",
        help="Load a mock pulsar with synthetic data for testing (default: False)",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging (default: False)",
    )
    return parser.parse_args(argv[1:])  # Skip script name


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv if argv is None else argv
    args = _parse_arguments(argv)

    # Configure logging first
    configure_logging(debug=args.debug)

    _configure_qt()
    _install_excepthook()

    # Check GUI environment before creating QApplication
    if not _ensure_gui_environment():
        return 1

    app = QApplication(argv)
    app.setApplicationName("Pylk")
    app.setOrganizationName("AEI")
    app.setOrganizationDomain("aei.mpg.de")
    app.setApplicationDisplayName("Pylk (PINT GUI)")
    app.setWindowIcon(QIcon())

    # Create main window using factory
    try:
        win = GuiFactory.create_main_window(args.gui, testpulsar=args.testpulsar)
        win.show()
        return app.exec()
    except (ValueError, NotImplementedError) as e:
        print(f"Error creating GUI: {e}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
