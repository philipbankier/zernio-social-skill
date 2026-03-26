# Post Schema Reference

## POST /posts — Full Schema

```json
{
  "content": "Post text (required)",
  "platforms": [...],          // required — see Platform Objects below
  "status": "draft|scheduled|published",
  "scheduledFor": "ISO-8601",  // REQUIRED for instant publish (use past timestamp)
  "title": "Internal label only — not posted",
  "hashtags": ["#tag1"],       // appended to content on publish
  "mentions": ["@user"],
  "mediaItems": [...],         // see Media Items below
  "timezone": "UTC",
  "visibility": "public|private",
  "crosspostingEnabled": true,
  "recycling": {
    "enabled": false,
    "gapFreq": "week|month",
    "contentVariations": ["Alt text A", "Alt text B"]
  },
  "tags": [],
  "metadata": {}
}
```

## Platform Objects

```json
{
  "platform": "twitter|linkedin|instagram|tiktok|youtube|reddit|facebook|bluesky|...",
  "accountId": "<account _id from GET /accounts>",
  "platformSpecificData": { ... },  // platform-specific options — see below
  "customMedia": []  // override mediaItems for this platform only
}
```

## platformSpecificData by Platform

### Twitter/X
```json
{
  "replySettings": "everyone|mentionedUsers|subscribers",
  "isThread": true,
  "threadTweets": ["Tweet 1 text", "Tweet 2 text", "..."]
}
```
- `isThread: true` + `threadTweets` array enables thread publishing
- Thread chaining via Zernio worker (not natively verified per tweet)
- Character limit: 280 per tweet (non-Premium)

### LinkedIn
```json
{
  "postType": "personal|organization",
  "organizationId": "urn:li:organization:..."
}
```
- Link in post body reduces reach — note "link in comments" in content instead

### Instagram
```json
{
  "postType": "feed|reel|story"
}
```
- Requires Business/Creator account
- Carousel: pass multiple `mediaItems` (2–10 images, same aspect ratio)
- Max 5 hashtags (2026 limit)
- Aspect ratios: 1:1, 4:5, or 1.91:1

### TikTok
```json
{
  "privacyLevel": "PUBLIC_TO_EVERYONE|MUTUAL_FRIEND_ONLY|SELF_ONLY",
  "disableDuet": false,
  "disableComment": false,
  "disableStitch": false
}
```
- Photo story: pass multiple image `mediaItems`
- Video: pass single video `mediaItem`
- Min 3s video duration; max 10 min

### YouTube
```json
{
  "title": "Video title (max 100 chars, required)",
  "privacyStatus": "public|private|unlisted",
  "isShort": true,
  "tags": ["tag1", "tag2"],
  "categoryId": "22",
  "defaultLanguage": "en"
}
```
- `isShort: true` → YouTube Shorts (9:16, max 60s) — no separate endpoint needed
- `title` is required for YouTube
- `content` becomes the video description

### Reddit
```json
{
  "subreddit": "LocalLLaMA",
  "postType": "text|link|image|video",
  "flair": "Discussion"
}
```
- `title` at top-level used as Reddit post title
- No hashtags (Reddit ignores them)
- New accounts with low karma will be rejected by many subreddits

### Facebook
```json
{
  "pageId": "...",
  "postType": "feed|reel|story"
}
```

### Bluesky
```json
{
  "language": "en"
}
```
- Max 300 chars
- Max 1MB per image

## Media Items

```json
{
  "url": "https://media.zernio.com/...",  // publicUrl from POST /media
  "type": "image|video",
  "altText": "Description for accessibility"
}
```

## Response Shape

```json
{
  "post": {
    "_id": "...",
    "status": "draft|scheduled|published",
    "platforms": [{
      "platform": "twitter",
      "status": "pending|published|failed",
      "platformPostId": "tweet_id_here",
      "platformPostUrl": "https://...",
      "publishedAt": "ISO-8601",
      "error": null
    }]
  },
  "message": "Post published successfully"
}
```

## Webhook Registration

```bash
POST /webhooks/settings
{
  "url": "https://your-endpoint.com/webhook",
  "events": ["post.published", "post.failed"],
  "secret": "optional-hmac-secret",
  "customHeaders": {}
}
```

Events: `post.published`, `post.failed`
