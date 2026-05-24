import hashlib
from PySide6.QtCore import QObject, QTimer, Signal, QByteArray, QBuffer, QIODevice
from PySide6.QtGui import QClipboard
from app.models import ClipboardItem
from datetime import datetime


MAX_TEXT_SIZE = 1_000_000


class ClipboardMonitor(QObject):
    new_item_signal = Signal(ClipboardItem)

    def __init__(self, clipboard: QClipboard):
        super().__init__()
        self._clipboard = clipboard
        self._timer = QTimer()
        self._timer.timeout.connect(self._check)
        self._last_text_hash: str | None = None
        self._last_image_hash: str | None = None

    def start(self, interval_ms: int = 500):
        self._timer.start(interval_ms)

    def stop(self):
        self._timer.stop()

    def _check(self):
        mime = self._clipboard.mimeData()
        if mime.hasImage():
            self._handle_image()
        elif mime.hasText():
            self._handle_text()

    def _handle_image(self):
        try:
            image = self._clipboard.image()
            if image.isNull():
                return

            ba = QByteArray()
            buf = QBuffer(ba)
            buf.open(QIODevice.OpenModeFlag.WriteOnly)
            image.save(buf, "PNG")
            buf.close()

            h = hashlib.sha256(ba.data()).hexdigest()
            if h == self._last_image_hash:
                return

            self._last_image_hash = h
            self._last_text_hash = None

            item = ClipboardItem(
                content_type="image",
                image_hash=h,
                created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            )
            self.new_item_signal.emit(item)
        except Exception:
            pass

    def _handle_text(self):
        text = self._clipboard.text()
        if not text:
            return

        if len(text) > MAX_TEXT_SIZE:
            text = text[:MAX_TEXT_SIZE]

        h = hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()
        if h == self._last_text_hash:
            return

        self._last_text_hash = h
        self._last_image_hash = None

        item = ClipboardItem(
            content_type="text",
            content=text,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )
        self.new_item_signal.emit(item)
