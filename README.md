# Zernio Social — OpenClaw/Hermes Agent Skill

Post, schedule, and manage social media content across X/Twitter, LinkedIn, Instagram, TikTok, YouTube, Reddit, and more via the [Zernio](https://zernio.com) API.

## What's Included

- `SKILL.md` — Agent skill definition with setup, workflow, and error handling
- `references/post-schema.md` — Full POST /posts schema with platform-specific options
- `references/platform-quirks.md` — Token lifetimes, constraints, and known limitations per platform
- `scripts/zernio.py` — CLI helper for common operations (accounts, upload, publish, draft, status, list, delete)
- `references/hermes-tweet.md` - Optional Hermes Tweet companion route for X/Twitter exploration, reads, and gated actions

## Setup

1. Get your API key from [zernio.com](https://zernio.com)
2. Set `ZERNIO_API_KEY` environment variable
3. Install as an agent skill or use the CLI directly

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

## Hermes Tweet Companion

Use [Hermes Tweet](https://github.com/Xquik-dev/hermes-tweet) when a Hermes
Agent workflow needs X/Twitter exploration, tweet reads, or confirmed gated
actions before or after a Zernio publishing flow. Keep Zernio Social as the
multi-platform publishing route.

## License

MIT
