import json
import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QLabel, QApplication, QMessageBox
)
from PySide6.QtGui import QGuiApplication
from PySide6.QtCore import QTimer, Qt

from app.database import Database
from app.image_store import ImageStore
from app.clipboard_monitor import ClipboardMonitor
from app.retention import RetentionManager
from app.models import ClipboardItem
from app.ui.search_bar import SearchBar
from app.ui.history_list import HistoryList
from app.ui.settings_dialog import SettingsDialog


SETTINGS_PATH = "D:/ClipboardHistory/settings.json"
DEFAULT_SETTINGS = {"max_entries": 500, "retention_days": 3}


class MainWindow(QMainWindow):
    def __init__(self, db: Database, store: ImageStore,
                 monitor: ClipboardMonitor, retention: RetentionManager):
        super().__init__()
        self.db = db
        self.store = store
        self.monitor = monitor
        self.retention = retention
        self._settings = dict(DEFAULT_SETTINGS)

        self.setWindowTitle("Clipboard History")
        self.setMinimumSize(500, 600)
        self.resize(550, 700)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.search_bar = SearchBar()
        self.search_bar.text_changed.connect(self._on_search)
        self.search_bar.settings_clicked.connect(self._open_settings)

        self.status_label = QLabel()
        self.status_label.setObjectName("status_label")

        self.history_list = HistoryList(self.store)

        layout.addWidget(self.search_bar)
        layout.addWidget(self.status_label)
        layout.addWidget(self.history_list, stretch=1)

        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(200)
        self._search_timer.timeout.connect(self.refresh_list)

        self.monitor.new_item_signal.connect(self._on_new_item)

    def load_settings(self):
        try:
            if os.path.exists(SETTINGS_PATH):
                with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                self._settings.update(loaded)
        except Exception:
            self._settings = dict(DEFAULT_SETTINGS)

    def save_settings(self):
        os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(self._settings, f, indent=2)

    def run_startup_cleanup(self):
        self.retention.run(
            max_entries=self._settings["max_entries"],
            retention_days=self._settings["retention_days"]
        )

    def refresh_list(self):
        search_text = self.search_bar.search_field.text().strip()
        items = self.db.get_all(
            search=search_text if search_text else "",
            limit=self._settings["max_entries"]
        )
        self.history_list.set_items(
            items,
            on_click=self._copy_to_clipboard,
            on_pin=self._toggle_pin,
            on_delete=self._delete_item,
        )
        total = self.db.count()
        visible = len(items)
        self.status_label.setText(f"Showing {visible} of {total} items")

    def _on_search(self, text: str):
        self._search_timer.start()

    def _on_new_item(self, item: ClipboardItem):
        try:
            if item.content_type == "image":
                clipboard = QApplication.clipboard()
                qimage = clipboard.image()
                if not qimage.isNull() and item.image_hash:
                    relative_path = self.store.save(qimage, item.image_hash)
                    item.image_path = relative_path

            self.db.insert(item)
            self.retention.run(
                max_entries=self._settings["max_entries"],
                retention_days=self._settings["retention_days"]
            )
            self.refresh_list()
        except Exception:
            pass

    def _copy_to_clipboard(self, item: ClipboardItem):
        clipboard = QApplication.clipboard()
        if item.content_type == "text" and item.content:
            clipboard.setText(item.content)
        elif item.content_type == "image" and item.image_path:
            pixmap = self.store.load(item.image_path)
            if pixmap:
                clipboard.setPixmap(pixmap)

    def _toggle_pin(self, item: ClipboardItem):
        item.pinned = not item.pinned
        self.db.set_pinned(item.id, item.pinned)
        self.refresh_list()

    def _delete_item(self, item: ClipboardItem):
        self.db.delete(item.id)
        if item.image_path:
            self.store.delete(item.image_path)
        self.refresh_list()

    def _open_settings(self):
        dialog = SettingsDialog(
            current_max_entries=self._settings["max_entries"],
            current_retention_days=self._settings["retention_days"],
            parent=self
        )
        if dialog.exec() == dialog.DialogCode.Accepted:
            self._settings["max_entries"] = dialog.get_max_entries()
            self._settings["retention_days"] = dialog.get_retention_days()
            self.save_settings()
            self.retention.run(
                max_entries=self._settings["max_entries"],
                retention_days=self._settings["retention_days"]
            )
            self.refresh_list()
