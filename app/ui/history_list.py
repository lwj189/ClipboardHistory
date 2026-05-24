from PySide6.QtWidgets import QScrollArea, QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from app.models import ClipboardItem
from app.image_store import ImageStore
from app.ui.history_item_widget import HistoryItemWidget


class HistoryList(QScrollArea):
    def __init__(self, image_store: ImageStore, parent=None):
        super().__init__(parent)
        self._image_store = image_store
        self._items: list[HistoryItemWidget] = []

        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        container.setStyleSheet("background: transparent;")
        self._layout = QVBoxLayout(container)
        self._layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._layout.setContentsMargins(6, 6, 6, 6)
        self._layout.setSpacing(4)

        self._empty_label = QLabel("No clipboard history yet.\nCopy some text or an image to get started.")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setStyleSheet(
            "QLabel { color: #5A7A9A; font-size: 14px; padding: 40px; border: none; background: transparent; }"
        )
        self._empty_label.hide()

        self.setWidget(container)

    def set_items(self, items: list[ClipboardItem],
                  on_click, on_pin, on_delete):
        self._clear()

        if not items:
            self._empty_label.show()
            self._layout.addWidget(self._empty_label)
            return

        self._empty_label.hide()
        for item in items:
            widget = HistoryItemWidget(item, self._image_store)
            widget.clicked.connect(on_click)
            widget.pin_toggled.connect(on_pin)
            widget.delete_requested.connect(on_delete)
            self._layout.addWidget(widget)
            self._items.append(widget)

    def _clear(self):
        for w in self._items:
            self._layout.removeWidget(w)
            w.deleteLater()
        self._items.clear()
        self._layout.removeWidget(self._empty_label)
