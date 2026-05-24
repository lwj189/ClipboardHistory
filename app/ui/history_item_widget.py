from datetime import datetime
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, Signal
from app.models import ClipboardItem
from app.image_store import ImageStore


class HistoryItemWidget(QWidget):
    clicked = Signal(ClipboardItem)
    pin_toggled = Signal(ClipboardItem)
    delete_requested = Signal(ClipboardItem)

    def __init__(self, item: ClipboardItem, image_store: ImageStore, parent=None):
        super().__init__(parent)
        self.item = item
        self._image_store = image_store
        self.setFixedHeight(64)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout()
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(10)

        self.icon_label = QLabel()
        self.icon_label.setFixedSize(48, 48)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet(
            "QLabel { background-color: #D6E9FF; border-radius: 6px; font-size: 18px; font-weight: bold; color: #4A90D9; }"
        )
        self._set_icon()

        self.content_label = QLabel()
        self.content_label.setStyleSheet(
            "QLabel { background: transparent; border: none; font-size: 13px; }"
        )
        self.content_label.setWordWrap(False)
        self.content_label.setTextFormat(Qt.TextFormat.PlainText)
        self._set_content()

        self.time_label = QLabel(self._relative_time(item.created_at))
        self.time_label.setFixedWidth(80)
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.time_label.setStyleSheet(
            "QLabel { background: transparent; border: none; color: #5A7A9A; font-size: 11px; }"
        )

        self.pin_btn = QPushButton("⭐" if item.pinned else "☆")
        self.pin_btn.setObjectName("pin_btn")
        self.pin_btn.setFixedSize(32, 32)
        self.pin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pin_btn.setToolTip("Pin this item" if not item.pinned else "Unpin this item")
        self.pin_btn.clicked.connect(lambda: self.pin_toggled.emit(self.item))

        self.delete_btn = QPushButton("✕")
        self.delete_btn.setObjectName("delete_btn")
        self.delete_btn.setFixedSize(32, 32)
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.setToolTip("Delete this item")
        self.delete_btn.clicked.connect(lambda: self.delete_requested.emit(self.item))

        layout.addWidget(self.icon_label)
        layout.addWidget(self.content_label, stretch=1)
        layout.addWidget(self.time_label)
        layout.addWidget(self.pin_btn)
        layout.addWidget(self.delete_btn)

        self.setLayout(layout)
        self._update_pinned_style()

    def _set_icon(self):
        if self.item.content_type == "image" and self.item.image_path:
            pixmap = self._image_store.load(self.item.image_path)
            if pixmap:
                self.icon_label.setPixmap(
                    pixmap.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                )
                self.icon_label.setStyleSheet("QLabel { background-color: #D6E9FF; border-radius: 6px; }")
                return
        self.icon_label.setText("Aa")

    def _set_content(self):
        if self.item.content_type == "text" and self.item.content:
            preview = self.item.content.replace("\n", " ").strip()
            if len(preview) > 120:
                preview = preview[:120] + "..."
            self.content_label.setText(preview)
        else:
            self.content_label.setText("[Image]")

    def _update_pinned_style(self):
        self.setProperty("pinned", self.item.pinned)
        self.style().unpolish(self)
        self.style().polish(self)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.item)
        super().mouseReleaseEvent(event)

    @staticmethod
    def _relative_time(iso_str: str) -> str:
        try:
            dt = datetime.strptime(iso_str, "%Y-%m-%d %H:%M:%S")
            diff = datetime.now() - dt
            if diff.days > 0:
                return f"{diff.days}d ago" if diff.days < 30 else dt.strftime("%m/%d")
            if diff.seconds >= 3600:
                return f"{diff.seconds // 3600}h ago"
            if diff.seconds >= 60:
                return f"{diff.seconds // 60}m ago"
            return "just now"
        except (ValueError, TypeError):
            return ""
