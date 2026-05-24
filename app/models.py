from dataclasses import dataclass


@dataclass
class ClipboardItem:
    id: int | None = None
    content_type: str = "text"
    content: str | None = None
    image_path: str | None = None
    image_hash: str | None = None
    created_at: str = ""
    pinned: bool = False
