from app.database import Database
from app.image_store import ImageStore


class RetentionManager:
    def __init__(self, db: Database, store: ImageStore):
        self.db = db
        self.store = store

    def run(self, max_entries: int = 500, retention_days: int = 3):
        deleted_age = self.db.delete_older_than(retention_days)
        deleted_count = self.db.delete_excess(max_entries)

        valid_paths = set(self.db.get_all_image_paths())
        self.store.delete_orphans(valid_paths)

        return deleted_age + deleted_count
