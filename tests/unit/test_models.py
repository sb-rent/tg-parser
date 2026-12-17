from datetime import datetime, timezone

from tg_parser.models import ParsedListing


def test_parsed_listing_json_nulls_and_empty_media():
    listing = ParsedListing(
        message_id=1,
        source="@bolgariarenda",
        raw_text="text",
        posted_at=datetime(2026, 11, 30, tzinfo=timezone.utc),
    )
    data = listing.to_dict()
    assert data["media_paths"] == []
    assert data["price_amount"] is None
    assert data["rooms"] is None
    assert data["contact_phone"] is None
    assert data["posted_at"] == "2026-11-30T00:00:00+00:00"
