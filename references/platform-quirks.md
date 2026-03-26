# Platform Quirks & Constraints

## Token Lifetimes

| Platform   | Lifetime | Auto-refresh | Notes |
|------------|----------|--------------|-------|
| Twitter/X  | ~2h      | Yes (offline.access scope) | Short-lived; refreshes on use |
| YouTube    | ~1h      | No           | Must reconnect via OAuth after expiry |
| TikTok     | 24h      | Yes          | `lastTokenRefreshAt` updated automatically |
| Reddit     | 24h      | Yes          | Reconnect if refresh fails |
| LinkedIn   | 60 days  | No           | Alert user ~day 55 |
| Instagram  | 60 days  | No           | Same as LinkedIn |
| Facebook   | 60 days  | No           | Same as LinkedIn |

Check `tokenExpiresAt` from `GET /accounts` before publishing. If expired, direct user to reconnect at zernio.com.

## Platform-Specific Constraints

### Twitter/X
- Duplicate content detection: X rejects identical text posted within ~30 min
- Free tier: 2-min video max; Premium: 10 min; Premium+: 120 min
- No hashtags in threads (looks spammy per social-skills guidance)
- Thread publishing: Zernio sends `isThread + threadTweets` — actual tweet chaining handled by Zernio worker; not natively verifiable per-tweet from API response

### LinkedIn
- Never put links in post body — kills reach; add "link in comments" note to content
- `w_member_social` scope required for posting
- Token expires silently at 60 days — no warning from API

### Instagram
- **Requires Business or Creator account** — personal accounts → 403
- Media containers expire after 24h — create and publish in same session
- Carousel: 2–10 items, same media type, consistent aspect ratio
- Max 5 hashtags per post (2026 platform limit)
- Request times out (~15-20s) for carousel with multiple images — poll GET /posts/:id to confirm

### TikTok
- Photo stories: pass multiple image `mediaItems` (up to 35 images)
- Max 5 pending API shares per 24h (spam_risk_too_many_pending_share)
- Development mode apps can only post to private accounts — requires TikTok review for public posting
- Request times out for multi-image posts — treat as async, poll to confirm

### YouTube
- `title` field in platformSpecificData is **required** — omitting causes validation failure
- `isShort: true` marks as Short — no separate endpoint needed
- YouTube token expires in ~1h and does NOT auto-refresh — highest reconnect risk
- New channels may have upload limit of 10/day

### Reddit
- New accounts / low karma → `not allowed to submit` on most subreddits
- `title` top-level field used as Reddit post title (not platformSpecificData)
- No hashtags — they don't exist on Reddit
- Token expires after 24h; reconnect if `platformStatus: inactive`

## Known API Limitations

| Feature | Status |
|---------|--------|
| Delete published post | ❌ Not supported — `DELETE /posts/:id` returns 400 for published |
| Analytics | ❌ Requires paid addon (`hasAnalyticsAccess: false`) |
| Inbox / DM replies | ❌ Requires paid addon (`INBOX_REQUIRED` error) |
| PATCH /posts/:id | ❌ Returns 405 — use PUT with full object |
| PUT on published posts | ❌ Returns 500 — published posts are immutable |
| GET /user, /billing, /usage | ❌ No plan/quota endpoints — quota is opaque |
| api.zernio.com | ❌ Dead Vercel deployment — use zernio.com/api/v1 |

## Async Publishing Behavior

Instagram and TikTok media posts (especially carousels) take 15-30s to process on Zernio's side. The initial HTTP request will time out, but the post usually succeeds. Do not retry immediately — instead:

1. Note the post `_id` from any partial response
2. Wait 10-15s
3. `GET /posts/:id` to check `status` and `platformPostId`
4. Only retry if status is still `pending` after 60s and no `platformPostId` exists

## Content Deduplication

Zernio uses a `contentHash` field internally. Posting identical content to the same platform within a short window may be rejected by the platform (not Zernio). Add minor variation or wait >30 min between identical posts.
