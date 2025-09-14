#!/usr/bin/env python3
"""Demo script for TOA selection functionality."""

import sys

from PyQt6.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget

from pylk.core.models.pulsar import PulsarModel
from pylk.gui.qt.widgets.plk_view import PlkView


class DemoWindow(QMainWindow):
    """Demo window showing TOA selection functionality."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pylk TOA Selection Demo")
        self.setGeometry(100, 100, 1200, 800)

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Add instructions
        instructions = QLabel(
            """
        <h3>TOA Selection Demo</h3>
        <p><b>Mouse Actions:</b></p>
        <ul>
        <li>Left click - Select/deselect individual TOAs</li>
        <li>Right click - Delete selected TOAs</li>
        <li>Click and drag - Select area (rectangular selection)</li>
        </ul>
        <p><b>Keyboard Shortcuts:</b></p>
        <ul>
        <li>r - Reset selection and plot</li>
        <li>u - Unselect all TOAs</li>
        <li>k - Rescale axes</li>
        <li>h - Show help</li>
        </ul>
        <p><b>Note:</b> This demo shows the UI components. To test with real data, load a PAR+TIM file.</p>
        """
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)

        # Create model and view
        self.model = PulsarModel()
        self.view = PlkView()
        self.view.set_model(self.model)

        layout.addWidget(self.view)

        # Connect model signals to show selection changes
        self.model.selectionChanged.connect(self._on_selection_changed)

    def _on_selection_changed(self, selected_mask):
        """Handle selection changes."""
        selected_count = selected_mask.sum() if hasattr(selected_mask, "sum") else 0
        self.statusBar().showMessage(f"Selected TOAs: {selected_count}")


def main():
    """Run the demo."""
    app = QApplication(sys.argv)

    window = DemoWindow()
    window.show()

    print("TOA Selection Demo")
    print("==================")
    print("This demo shows the TOA selection functionality.")
    print("The interface is ready, but you need to load a PAR+TIM file to see actual data.")
    print("Use File > Open Project to load a PINT project with TOA data.")
    print()
    print("Available interactions:")
    print("- Left click: Select/deselect TOAs")
    print("- Right click: Delete selected TOAs")
    print("- Click and drag: Area selection")
    print("- Keyboard shortcuts: r, u, k, h")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
