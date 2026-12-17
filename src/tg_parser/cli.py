import argparse
import asyncio
import json
from pathlib import Path

from tg_parser.client import create_client
from tg_parser.config import Settings
from tg_parser.extractors.bolgariarenda import SOURCE
from tg_parser.listings import process_latest_bolgariarenda_listing
from tg_parser.parser import iter_channel_posts


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Parse posts from a Telegram channel using Telethon.",
    )
    parser.add_argument(
        "--channel",
        help="Channel username or link (overrides TELEGRAM_CHANNEL env var)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Number of recent posts to fetch in raw mode (default: 100)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Raw mode: JSON file path. Listings mode: output directory root "
        "(default: ./output)",
    )
    parser.add_argument(
        "--listings",
        action="store_true",
        help="Extract the latest @bolgariarenda listing and save photos/videos locally",
    )
    return parser


async def _run_raw(args: argparse.Namespace) -> None:
    settings = Settings.from_env()
    channel = args.channel or settings.channel

    client = create_client(settings)
    await client.start()

    posts = []
    async for post in iter_channel_posts(client, channel, limit=args.limit):
        posts.append(post)
        print(f"[{post.message_id}] {post.date.isoformat()}")
        if post.text:
            preview = post.text.replace("\n", " ")[:120]
            print(f"  {preview}{'...' if len(post.text) > 120 else ''}")

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        payload = [
            {
                "message_id": p.message_id,
                "channel_id": p.channel_id,
                "text": p.text,
                "date": p.date.isoformat(),
                "views": p.views,
                "forwards": p.forwards,
                "has_media": p.has_media,
                "media_type": p.media_type,
                "urls": p.urls,
            }
            for p in posts
        ]
        args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
        print(f"\nWrote {len(posts)} posts to {args.output}")

    await client.disconnect()


async def _run_listings(args: argparse.Namespace) -> None:
    settings = Settings.from_env()
    channel = args.channel or SOURCE
    output_root = args.output or Path("output")

    client = create_client(settings)
    await client.start()

    result = await process_latest_bolgariarenda_listing(
        client,
        channel=channel,
        output_root=output_root,
    )
    await client.disconnect()

    if result.skipped:
        print(f"Skipped latest post ({result.skip_reason}). No listing.json written.")
        return

    listing = result.listing
    assert listing is not None
    print(f"Listing message_id={listing.message_id}")
    print(f"  rooms={listing.rooms} price={listing.price_amount} {listing.price_currency}")
    print(f"  location={listing.location_text}")
    print(f"  media_files={len(listing.media_paths)}")
    print(f"  wrote {result.listing_json_path}")


async def _run(args: argparse.Namespace) -> None:
    if args.listings:
        await _run_listings(args)
    else:
        await _run_raw(args)


def main() -> None:
    args = _build_parser().parse_args()
    asyncio.run(_run(args))


if __name__ == "__main__":
    main()
