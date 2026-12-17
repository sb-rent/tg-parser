from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class ParsedPost:
    """Normalized representation of a Telegram channel post."""

    message_id: int
    channel_id: int
    text: str | None
    date: datetime
    views: int | None = None
    forwards: int | None = None
    has_media: bool = False
    media_type: str | None = None
    urls: list[str] = field(default_factory=list)
    raw: dict = field(default_factory=dict)


@dataclass
class ParsedListing:
    """Structured rental listing extracted from a Telegram post/album."""

    message_id: int
    source: str
    raw_text: str
    posted_at: datetime | None = None
    message_ids: list[int] = field(default_factory=list)
    media_paths: list[str] = field(default_factory=list)
    price_amount: float | None = None
    price_currency: str | None = None
    rooms: int | None = None
    contact_phone: str | None = None
    contact_telegram: str | None = None
    location_text: str | None = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if self.posted_at is not None:
            data["posted_at"] = self.posted_at.isoformat()
        return data
