import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_id: int
    api_hash: str
    session_name: str
    channel: str
    session_dir: Path = Path(".")

    @classmethod
    def from_env(cls) -> "Settings":
        api_id = os.getenv("TELEGRAM_API_ID")
        api_hash = os.getenv("TELEGRAM_API_HASH")
        session_name = os.getenv("TELEGRAM_SESSION_NAME", "tg_parser_session")
        channel = os.getenv("TELEGRAM_CHANNEL")

        missing = [
            name
            for name, value in [
                ("TELEGRAM_API_ID", api_id),
                ("TELEGRAM_API_HASH", api_hash),
                ("TELEGRAM_CHANNEL", channel),
            ]
            if not value
        ]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

        return cls(
            api_id=int(api_id),
            api_hash=api_hash,
            session_name=session_name,
            channel=channel,
        )
