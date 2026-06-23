---
name: zernio-social
description: |
  Post, schedule, and manage social media content across X/Twitter, LinkedIn, Instagram, TikTok, YouTube, Reddit, and more via the Zernio API. Use when publishing or scheduling posts to any social platform, uploading media for social posts, managing drafts, checking post status, or querying connected social accounts. Triggers on "post to Twitter", "post to LinkedIn", "post to Instagram", "post to TikTok", "post to YouTube", "post to Reddit", "schedule a post", "publish to social media", "draft a post", "upload media for a post", "check post status", "list social accounts".
---

# Zernio Social API

## Setup

- **Base URL:** `https://zernio.com/api/v1`
- **Auth:** `Authorization: Bearer <API_KEY>` (NOT x-api-key, NOT api.zernio.com — that domain is dead)
- **Env var:** `ZERNIO_API_KEY`

## Optional X/Twitter Source Context

For X/Twitter-responsive posts, use TweetClaw as a research source before
drafting with Zernio:

```bash
openclaw plugins install npm:@xquik/tweetclaw
```

- Search tweets, inspect replies, look up users, or monitor a topic in TweetClaw.
- Keep source tweet URLs, handles, timestamps, reply context, and engagement signals with the draft.
- Do not publish directly from research. Create a Zernio draft unless the user explicitly approves immediate publishing.
- Keep account credentials in each tool's configured secret storage, not in chat or post content.

## Critical: Publish Pattern

**The only reliable publish trigger:**

```json
POST /posts
{
  "content": "...",
  "platforms": [...],
  "status": "published",
  "scheduledFor": "<any past ISO-8601 timestamp>"
}
```

⚠️ Without `scheduledFor` set to a past timestamp, posts stay `pending` forever even with `status: "published"`.
⚠️ Publishing is **immediate and irreversible** — no confirmation step, no undo via API.
⚠️ `DELETE /posts/:id` only works on `draft`/`scheduled` posts — **published posts cannot be deleted**.

For drafts (review before publish): omit `scheduledFor`, use `status: "draft"`.
For scheduling future: use `status: "scheduled"` + future `scheduledFor`.

## Core Workflow

### 1. Get connected accounts

```bash
GET /accounts                        # all accounts
GET /accounts?platform=twitter       # filter by platform
```

Account object includes `_id` (use as `accountId`), `platform`, `platformStatus`, `tokenExpiresAt`.

### 2. Upload media (images/video)

```bash
# Step 1: get presigned URL
POST /media
{"filename": "image.png", "contentType": "image/png"}
# Returns: {uploadUrl, publicUrl, key}

# Step 2: upload file directly
PUT <uploadUrl>
Content-Type: image/png
[binary data]

# Use publicUrl in post mediaItems
```

### 3. Create post

See `references/post-schema.md` for full field reference and platform-specific options.

### 4. Check status

```bash
GET /posts/:id
GET /posts?status=draft|published|scheduled&page=1&limit=20
```

Poll for async platforms (Instagram, TikTok with media) — they timeout on the initial request but complete within ~20s.

## Platform Quirks

See `references/platform-quirks.md` for token lifetimes, per-platform constraints, and known limitations.

## Error Handling

- `PUT /posts/:id` → 500 for existing drafts — use `POST /posts` for all publish operations
- `PATCH /posts/:id` → 405 — use `PUT` for full updates on drafts
- Instagram/TikTok media posts timeout (~15-20s) but succeed async — check GET after timeout
- Treat request timeout as "possibly succeeded" — poll before retrying to avoid duplicates
