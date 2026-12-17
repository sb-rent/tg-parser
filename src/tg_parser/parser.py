import re
from collections.abc import AsyncIterator

from telethon import TelegramClient
from telethon.tl.custom.message import Message

from tg_parser.models import ParsedPost

_URL_PATTERN = re.compile(r"https?://[^\s]+")


def _extract_urls(text: str | None) -> list[str]:
    if not text:
        return []
    return _URL_PATTERN.findall(text)


def _media_type(message: Message) -> str | None:
    if message.photo:
        return "photo"
    if message.video:
        return "video"
    if message.document:
        return "document"
    if message.audio:
        return "audio"
    if message.voice:
        return "voice"
    if message.sticker:
        return "sticker"
    if message.poll:
        return "poll"
    return None


def parse_message(message: Message) -> ParsedPost:
    """Convert a Telethon message into a ParsedPost."""
    text = message.message or message.text
    media_type = _media_type(message)

    return ParsedPost(
        message_id=message.id,
        channel_id=message.chat_id or 0,
        text=text,
        date=message.date,
        views=message.views,
        forwards=message.forwards,
        has_media=media_type is not None,
        media_type=media_type,
        urls=_extract_urls(text),
        raw={
            "grouped_id": message.grouped_id,
            "reply_to_msg_id": message.reply_to_msg_id,
        },
    )


async def iter_channel_posts(
    client: TelegramClient,
    channel: str,
    *,
    limit: int | None = 100,
    min_id: int = 0,
    max_id: int | None = None,
) -> AsyncIterator[ParsedPost]:
    """
    Iterate over posts from a Telegram channel.

    Args:
        client: Connected Telethon client.
        channel: Channel username (e.g. @channel) or invite link.
        limit: Max number of messages to fetch. None for all available.
        min_id: Only messages with ID greater than this value.
        max_id: Only messages with ID less than or equal to this value.
    """
    kwargs: dict = {"limit": limit, "min_id": min_id}
    # Telethon's iter_messages does not accept max_id=None (TypeError on compare).
    if max_id is not None:
        kwargs["max_id"] = max_id

    async for message in client.iter_messages(channel, **kwargs):
        if not isinstance(message, Message):
            continue
        yield parse_message(message)
