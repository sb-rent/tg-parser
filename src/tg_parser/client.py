from telethon import TelegramClient
from telethon.sessions import StringSession

from tg_parser.config import Settings


def create_client(settings: Settings) -> TelegramClient:
    """Create and return a configured Telethon client."""
    session_path = settings.session_dir / settings.session_name
    return TelegramClient(
        str(session_path),
        settings.api_id,
        settings.api_hash,
    )


def create_client_from_string_session(
    settings: Settings,
    session_string: str,
) -> TelegramClient:
    """Create a client from an existing string session (optional, for serverless use)."""
    return TelegramClient(
        StringSession(session_string),
        settings.api_id,
        settings.api_hash,
    )
