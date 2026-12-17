"""Download photo/video attachments from Telethon messages."""

from __future__ import annotations

from pathlib import Path

from telethon import TelegramClient
from telethon.tl.custom.message import Message


def _is_photo(message: Message) -> bool:
    return bool(message.photo)


def _is_video(message: Message) -> bool:
    if message.video:
        return True
    if message.document and (message.file and message.file.mime_type or "").startswith("video/"):
        return True
    return False


async def download_listing_media(
    client: TelegramClient,
    messages: list[Message],
    output_dir: Path,
) -> list[str]:
    """
    Download photos and videos from messages into output_dir.

    Returns relative or absolute path strings for saved files (sorted by message id).
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    photo_idx = 0
    video_idx = 0

    for message in sorted(messages, key=lambda m: m.id):
        if _is_photo(message):
            photo_idx += 1
            target = output_dir / f"photo_{photo_idx:03d}.jpg"
            path = await client.download_media(message, file=str(target))
            if path:
                saved.append(str(Path(path)))
            continue

        if _is_video(message):
            video_idx += 1
            ext = ".mp4"
            if message.file and message.file.ext:
                ext = message.file.ext
            target = output_dir / f"video_{video_idx:03d}{ext}"
            path = await client.download_media(message, file=str(target))
            if path:
                saved.append(str(Path(path)))

    return saved
