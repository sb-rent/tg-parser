"""Text extractor for @bolgariarenda rental posts."""

from __future__ import annotations

import re
from datetime import datetime

from tg_parser.models import ParsedListing

SOURCE = "@bolgariarenda"

_PRICE_PATTERN = re.compile(
    r"(?P<amount>\d+(?:[.,]\d+)?)\s*(?P<currency>€|eur|euro|евро)",
    re.IGNORECASE,
)
_ROOMS_PATTERN = re.compile(
    r"(?P<rooms>\d+)\s*[-–]?\s*(?:х|x)?\s*комнат",
    re.IGNORECASE,
)
_PHONE_PATTERN = re.compile(r"\+?\d[\d\s\-()]{7,}\d")
_TG_HANDLE_PATTERN = re.compile(r"(?<!\w)@([A-Za-z][\w_]{3,})")
_LOCATION_LINE_PATTERN = re.compile(
    r"^(?:🏡|🏠|📍)\s*(?P<loc>.+?)\s*$",
    re.MULTILINE,
)

_LISTING_HINTS = re.compile(
    r"(квартир|апартамент|студи|комнат|аренда|€|евро|\beur\b|свободн)",
    re.IGNORECASE,
)


def _parse_amount(raw: str) -> float:
    return float(raw.replace(",", "."))


def _is_listing(text: str) -> bool:
    if not text or not text.strip():
        return False
    has_hint = bool(_LISTING_HINTS.search(text))
    has_price = bool(_PRICE_PATTERN.search(text))
    has_rooms = bool(_ROOMS_PATTERN.search(text))
    return has_hint and (has_price or has_rooms)


def extract_bolgariarenda_listing(
    *,
    text: str | None,
    message_id: int,
    message_ids: list[int] | None = None,
    posted_at: datetime | None = None,
) -> ParsedListing | None:
    """
    Extract a listing from Bolgariarenda post text.

    Returns None when the text is not a rental listing.
    """
    raw = (text or "").strip()
    if not _is_listing(raw):
        return None

    price_amount: float | None = None
    price_currency: str | None = None
    prices = list(_PRICE_PATTERN.finditer(raw))
    if prices:
        # Prefer the last amount when multiple prices appear (often old + discounted).
        match = prices[-1]
        price_amount = _parse_amount(match.group("amount"))
        currency = match.group("currency").lower()
        price_currency = "EUR" if currency in {"€", "eur", "euro", "евро"} else currency.upper()

    rooms: int | None = None
    rooms_match = _ROOMS_PATTERN.search(raw)
    if rooms_match:
        rooms = int(rooms_match.group("rooms"))

    contact_phone: str | None = None
    phone_match = _PHONE_PATTERN.search(raw)
    if phone_match:
        contact_phone = re.sub(r"[\s\-()]", "", phone_match.group(0))

    contact_telegram: str | None = None
    for handle in _TG_HANDLE_PATTERN.finditer(raw):
        name = handle.group(1)
        if name.lower() != "bolgariarenda":
            contact_telegram = f"@{name}"
            break

    location_parts = [m.group("loc").strip() for m in _LOCATION_LINE_PATTERN.finditer(raw)]
    location_text = " / ".join(location_parts) if location_parts else None

    ids = message_ids or [message_id]
    return ParsedListing(
        message_id=message_id,
        source=SOURCE,
        raw_text=raw,
        posted_at=posted_at,
        message_ids=ids,
        media_paths=[],
        price_amount=price_amount,
        price_currency=price_currency,
        rooms=rooms,
        contact_phone=contact_phone,
        contact_telegram=contact_telegram,
        location_text=location_text,
    )
