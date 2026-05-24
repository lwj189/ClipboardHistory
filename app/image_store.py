import os
from PySide6.QtGui import QImage, QPixmap


class ImageStore:
    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        os.makedirs(root_dir, exist_ok=True)

    def save(self, qimage: QImage, image_hash: str) -> str:
        """Save image as PNG if not already stored. Returns relative path."""
        filename = f"{image_hash}.png"
        filepath = os.path.join(self.root_dir, filename)

        if not os.path.exists(filepath):
            qimage.save(filepath, "PNG")

        return f"images/{filename}"

    def load(self, relative_path: str) -> QPixmap | None:
        """Load an image from a relative path, returning a QPixmap."""
        filepath = os.path.join(os.path.dirname(self.root_dir), relative_path)
        if os.path.exists(filepath):
            return QPixmap(filepath)
        return None

    def delete(self, relative_path: str):
        """Delete an image file by relative path."""
        filepath = os.path.join(os.path.dirname(self.root_dir), relative_path)
        if os.path.exists(filepath):
            os.remove(filepath)

    def delete_orphans(self, valid_paths: set):
        """Remove image files not referenced by any database entry."""
        for filename in os.listdir(self.root_dir):
            full_path = os.path.join(self.root_dir, filename)
            if not os.path.isfile(full_path):
                continue
            relative = f"images/{filename}"
            if relative not in valid_paths:
                os.remove(full_path)
