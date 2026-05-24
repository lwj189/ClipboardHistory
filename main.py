import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from PySide6.QtWidgets import QApplication, QMessageBox
from app.database import Database
from app.image_store import ImageStore
from app.clipboard_monitor import ClipboardMonitor
from app.retention import RetentionManager
from app.ui.main_window import MainWindow
from app.ui.theme import LIGHT_BLUE_STYLESHEET


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ClipboardHistory")
    app.setStyleSheet(LIGHT_BLUE_STYLESHEET)

    db_path = "D:/ClipboardHistory/clipboard.db"
    images_dir = "D:/ClipboardHistory/images"

    try:
        db = Database(db_path)
        store = ImageStore(images_dir)
    except Exception as e:
        QMessageBox.critical(
            None, "Error",
            f"Failed to initialize storage at D:\\ClipboardHistory\\\n\n{str(e)}\n\n"
            "Please ensure the D: drive is available and writable."
        )
        sys.exit(1)

    retention = RetentionManager(db, store)
    monitor = ClipboardMonitor(app.clipboard())

    window = MainWindow(db, store, monitor, retention)
    window.load_settings()
    window.run_startup_cleanup()
    window.refresh_list()

    monitor.start()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
