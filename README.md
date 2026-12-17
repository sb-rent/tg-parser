# tg-parser

Parse posts from Telegram channels using [Telethon](https://docs.telethon.dev/).

## Setup

1. Create a virtual environment and install dependencies:

```bash
cd tg-parser
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Get `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` from [my.telegram.org](https://my.telegram.org/apps).

3. Join the target chat in Telegram with the same account (for `@bolgariarenda`, open https://t.me/bolgariarenda and Join). Telethon can only read history for chats your session can access.

4. On first run, Telethon will prompt for your phone number and login code to create a session file.

## Usage

### Raw posts

Fetch recent posts from a channel:

```bash
python -m tg_parser --limit 50
```

Override channel and save output to JSON:

```bash
python -m tg_parser --channel @bolgariarenda --limit 1 --output output/raw_latest.json
```

### Latest Bolgariarenda listing (text + photos/videos)

Extract the **latest** post from `@bolgariarenda` (including media album siblings), parse listing fields, and save photos/videos locally:

```bash
python -m tg_parser --listings --output output
```

Artifacts land under `output/bolgariarenda/<message_id>/`:

- `listing.json` — structured listing (price, rooms, location, media paths, …)
- `photo_*.jpg` / `video_*.mp4` — downloaded attachments

If the latest post is not a rental listing, the command skips and does not write `listing.json`.

Membership note: your Telethon session account must already be a member of `@bolgariarenda`.

## Project structure

```
tg-parser/
├── src/tg_parser/
│   ├── cli.py                 # CLI entry point
│   ├── client.py              # Telethon client factory
│   ├── config.py              # Environment-based settings
│   ├── models.py              # ParsedPost / ParsedListing
│   ├── parser.py              # Channel message parsing
│   ├── album.py               # Media album resolution
│   ├── media.py               # Photo/video download
│   ├── listings.py            # Latest-listing compose flow
│   └── extractors/
│       └── bolgariarenda.py   # @bolgariarenda text extractor
├── tests/
├── .env.example
├── requirements.txt
└── pyproject.toml
```

## Next steps

- Persist parsed listings to a database or forward to SB-rent backend API
- Schedule periodic parsing with cron or a task runner
- Support bulk/history listing extraction beyond the latest post
