from PySide6.QtWidgets import (
    QDialog, QFormLayout, QSpinBox, QComboBox,
    QDialogButtonBox, QVBoxLayout
)
from PySide6.QtCore import Qt


class SettingsDialog(QDialog):
    def __init__(self, current_max_entries: int, current_retention_days: int, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setFixedSize(320, 180)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        layout = QVBoxLayout()
        form = QFormLayout()

        self.max_entries_spin = QSpinBox()
        self.max_entries_spin.setRange(50, 5000)
        self.max_entries_spin.setSingleStep(50)
        self.max_entries_spin.setValue(current_max_entries)

        self.retention_combo = QComboBox()
        self.retention_combo.addItems(["1 day", "3 days", "5 days"])
        day_to_index = {1: 0, 3: 1, 5: 2}
        self.retention_combo.setCurrentIndex(day_to_index.get(current_retention_days, 1))

        form.addRow("Max entries:", self.max_entries_spin)
        form.addRow("Keep for:", self.retention_combo)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addLayout(form)
        layout.addSpacing(10)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def get_max_entries(self) -> int:
        return self.max_entries_spin.value()

    def get_retention_days(self) -> int:
        return int(self.retention_combo.currentText().split()[0])
