"""Compose latest-post listing extraction + media download."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from telethon import TelegramClient
from telethon.tl.custom.message import Message

from tg_parser.album import album_caption, resolve_album_messages
from tg_parser.extractors.bolgariarenda import SOURCE, extract_bolgariarenda_listing
from tg_parser.media import download_listing_media
from tg_parser.models import ParsedListing


@dataclass
class ListingRunResult:
    listing: ParsedListing | None
    skipped: bool
    skip_reason: str | None = None
    output_dir: Path | None = None
    listing_json_path: Path | None = None


async def fetch_latest_message(client: TelegramClient, channel: str) -> Message | None:
    messages = await client.get_messages(channel, limit=1)
    if not messages:
        return None
    message = messages[0]
    return message if isinstance(message, Message) else None


async def process_latest_bolgariarenda_listing(
    client: TelegramClient,
    *,
    channel: str = SOURCE,
    output_root: Path,
) -> ListingRunResult:
    """
    Fetch the latest post from channel, extract listing, download media, write listing.json.

    On skip: does not write listing.json or media files.
    """
    latest = await fetch_latest_message(client, channel)
    if latest is None:
        return ListingRunResult(listing=None, skipped=True, skip_reason="no_messages")

    album = await resolve_album_messages(client, channel, latest)
    text = album_caption(album)
    primary_id = album[0].id
    listing = extract_bolgariarenda_listing(
        text=text,
        message_id=primary_id,
        message_ids=[m.id for m in album],
        posted_at=album[0].date,
    )
    if listing is None:
        return ListingRunResult(
            listing=None,
            skipped=True,
            skip_reason="non_listing",
            output_dir=None,
            listing_json_path=None,
        )

    out_dir = output_root / "bolgariarenda" / str(primary_id)
    media_paths = await download_listing_media(client, album, out_dir)
    listing.media_paths = media_paths

    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "listing.json"
    json_path.write_text(
        json.dumps(listing.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return ListingRunResult(
        listing=listing,
        skipped=False,
        output_dir=out_dir,
        listing_json_path=json_path,
    )
