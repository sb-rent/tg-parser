from pathlib import Path

from tg_parser.extractors.bolgariarenda import extract_bolgariarenda_listing

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "bolgariarenda"


def test_extracts_latest_listing_fixture():
    text = (FIXTURES / "latest_listing.txt").read_text(encoding="utf-8")
    listing = extract_bolgariarenda_listing(text=text, message_id=65394, message_ids=[65394, 65402])
    assert listing is not None
    assert listing.source == "@bolgariarenda"
    assert listing.rooms == 2
    assert listing.price_amount == 300.0
    assert listing.price_currency == "EUR"
    assert listing.location_text is not None
    assert "Солнечный Берег" in listing.location_text
    assert "Даун Парк" in listing.location_text
    assert listing.media_paths == []


def test_skips_non_listing_fixture():
    text = (FIXTURES / "non_listing.txt").read_text(encoding="utf-8")
    assert extract_bolgariarenda_listing(text=text, message_id=1) is None
