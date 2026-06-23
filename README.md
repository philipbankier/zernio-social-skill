# Zernio Social — OpenClaw/Hermes Agent Skill

Post, schedule, and manage social media content across X/Twitter, LinkedIn, Instagram, TikTok, YouTube, Reddit, and more via the [Zernio](https://zernio.com) API.

## What's Included

- `SKILL.md` — Agent skill definition with setup, workflow, and error handling
- `references/post-schema.md` — Full POST /posts schema with platform-specific options
- `references/platform-quirks.md` — Token lifetimes, constraints, and known limitations per platform
- `scripts/zernio.py` — CLI helper for common operations (accounts, upload, publish, draft, status, list, delete)

## Setup

1. Get your API key from [zernio.com](https://zernio.com)
2. Set `ZERNIO_API_KEY` environment variable
3. Install as an agent skill or use the CLI directly

## Optional X/Twitter Research

When a post should respond to live X/Twitter context, use
[TweetClaw](https://github.com/Xquik-dev/tweetclaw) in OpenClaw to search
tweets, inspect replies, look up users, or monitor a topic before drafting.
Keep TweetClaw as source-gathering context: record the tweet URLs, handles,
timestamps, reply context, and engagement signals you used, then create a
Zernio draft for review before publishing.

## Usage (CLI)

```bash
export ZERNIO_API_KEY=your_key_here

# List connected accounts
python3 scripts/zernio.py accounts

# Publish a tweet
python3 scripts/zernio.py publish --content "Hello world" --platform twitter --account-id <id>

# Create a draft
python3 scripts/zernio.py draft --content "Review this first" --platform linkedin --account-id <id>

# Check post status
python3 scripts/zernio.py status --id <post_id>
```

## License

MIT
