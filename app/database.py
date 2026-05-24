import sqlite3
import os
from app.models import ClipboardItem


class Database:
    def __init__(self, db_path: str):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS clipboard_items (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_type  TEXT NOT NULL CHECK(content_type IN ('text', 'image')),
                    content       TEXT,
                    image_path    TEXT,
                    image_hash    TEXT,
                    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                    pinned        INTEGER NOT NULL DEFAULT 0
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_created_desc
                ON clipboard_items(created_at DESC)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_pinned
                ON clipboard_items(pinned)
            """)

    def insert(self, item: ClipboardItem) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                """INSERT INTO clipboard_items (content_type, content, image_path, image_hash, created_at, pinned)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (item.content_type, item.content, item.image_path, item.image_hash, item.created_at, int(item.pinned))
            )
            return cursor.lastrowid

    def get_all(self, search: str = "", limit: int = 500) -> list[ClipboardItem]:
        with self._connect() as conn:
            if search:
                rows = conn.execute(
                    """SELECT * FROM clipboard_items
                       WHERE content LIKE ?
                       ORDER BY pinned DESC, created_at DESC
                       LIMIT ?""",
                    (f"%{search}%", limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    """SELECT * FROM clipboard_items
                       ORDER BY pinned DESC, created_at DESC
                       LIMIT ?""",
                    (limit,)
                ).fetchall()
        return [self._row_to_item(row) for row in rows]

    def get_by_id(self, item_id: int) -> ClipboardItem | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM clipboard_items WHERE id = ?", (item_id,)
            ).fetchone()
        return self._row_to_item(row) if row else None

    def delete(self, item_id: int):
        with self._connect() as conn:
            conn.execute("DELETE FROM clipboard_items WHERE id = ?", (item_id,))

    def set_pinned(self, item_id: int, pinned: bool):
        with self._connect() as conn:
            conn.execute(
                "UPDATE clipboard_items SET pinned = ? WHERE id = ?",
                (int(pinned), item_id)
            )

    def count(self) -> int:
        with self._connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM clipboard_items").fetchone()[0]

    def delete_older_than(self, days: int) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                """DELETE FROM clipboard_items
                   WHERE pinned = 0
                   AND created_at < datetime('now', 'localtime', ?)""",
                (f"-{days} days",)
            )
            return cursor.rowcount

    def delete_excess(self, max_entries: int) -> int:
        with self._connect() as conn:
            count = conn.execute("SELECT COUNT(*) FROM clipboard_items").fetchone()[0]
            if count <= max_entries:
                return 0
            cursor = conn.execute(
                """DELETE FROM clipboard_items WHERE id IN (
                       SELECT id FROM clipboard_items
                       WHERE pinned = 0
                       ORDER BY created_at ASC
                       LIMIT ?
                   )""",
                (count - max_entries,)
            )
            return cursor.rowcount

    def get_all_image_paths(self) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT image_path FROM clipboard_items WHERE image_path IS NOT NULL"
            ).fetchall()
        return [row["image_path"] for row in rows]

    def _row_to_item(self, row: sqlite3.Row) -> ClipboardItem:
        return ClipboardItem(
            id=row["id"],
            content_type=row["content_type"],
            content=row["content"],
            image_path=row["image_path"],
            image_hash=row["image_hash"],
            created_at=row["created_at"],
            pinned=bool(row["pinned"]),
        )
