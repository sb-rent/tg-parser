"""Resolve Telegram media albums (grouped messages)."""

from __future__ import annotations

from telethon import TelegramClient
from telethon.tl.custom.message import Message


async def resolve_album_messages(
    client: TelegramClient,
    channel: str,
    latest: Message,
    *,
    scan_limit: int = 30,
) -> list[Message]:
    """
    Return all messages in the same album as `latest`, oldest-first.

    If `latest` has no grouped_id, returns [latest].
    """
    if not latest.grouped_id:
        return [latest]

    nearby = await client.get_messages(channel, limit=scan_limit)
    album = [m for m in nearby if isinstance(m, Message) and m.grouped_id == latest.grouped_id]
    album.sort(key=lambda m: m.id)
    return album or [latest]


def album_caption(messages: list[Message]) -> str:
    """Prefer the first non-empty text/caption in the album."""
    for message in messages:
        text = (message.message or message.text or "").strip()
        if text:
            return text
    return ""
