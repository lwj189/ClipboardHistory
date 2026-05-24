from PySide6.QtWidgets import QWidget, QHBoxLayout, QLineEdit, QPushButton
from PySide6.QtCore import Signal


class SearchBar(QWidget):
    text_changed = Signal(str)
    settings_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(50)

        layout = QHBoxLayout()
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(10)

        self.search_field = QLineEdit()
        self.search_field.setPlaceholderText("Search clipboard history...")
        self.search_field.textChanged.connect(self.text_changed.emit)

        self.settings_btn = QPushButton("Settings")
        self.settings_btn.setObjectName("settings_btn")
        self.settings_btn.clicked.connect(self.settings_clicked.emit)

        layout.addWidget(self.search_field, stretch=1)
        layout.addWidget(self.settings_btn)

        self.setLayout(layout)
