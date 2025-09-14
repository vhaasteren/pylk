"""Central placeholder widget for MainWindow."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget


class CentralPlaceholder(QWidget):
    """Temporary central widget until plotting/view panes are added."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        lay = QVBoxLayout(self)
        title = QLabel("<h2>Welcome to Pylk</h2>")
        subtitle = QLabel("This is the new Qt6 GUI scaffold. Open a .par/.tim to get started.")
        subtitle.setWordWrap(True)
        for w in (title, subtitle):
            w.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        lay.addStretch(1)
        lay.addWidget(title)
        lay.addWidget(subtitle)
        lay.addStretch(2)
