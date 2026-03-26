#!/usr/bin/env python3
"""
Zernio Social API helper — CLI for common operations.

Usage:
  python3 zernio.py accounts [--platform PLATFORM]
  python3 zernio.py upload <file_path> [--content-type TYPE]
  python3 zernio.py publish --content TEXT --platform PLATFORM --account-id ID [--media-url URL ...] [--title TITLE] [--hashtags TAG ...] [--thread TWEET ...]
  python3 zernio.py draft  --content TEXT --platform PLATFORM --account-id ID
  python3 zernio.py status --id POST_ID
  python3 zernio.py list [--status STATUS] [--limit N]
  python3 zernio.py delete --id POST_ID

Environment:
  ZERNIO_API_KEY  (required)
"""

import os
import sys
import json
import argparse
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path


BASE_URL = "https://zernio.com/api/v1"
PAST_TS = "2026-01-01T00:00:00Z"  # fixed past timestamp — triggers immediate publish


def get_key() -> str:
    key = os.environ.get("ZERNIO_API_KEY", "")
    if not key:
        print("Error: ZERNIO_API_KEY not set", file=sys.stderr)
        sys.exit(1)
    return key


def api(method: str, path: str, body: dict | None = None, raw_body: bytes | None = None, content_type: str = "application/json") -> dict:
    key = get_key()
    url = f"{BASE_URL}{path}"
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        content_type = "application/json"
    elif raw_body is not None:
        data = raw_body

    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {key}")
    if data:
        req.add_header("Content-Type", content_type)

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body_text = e.read().decode(errors="replace")
        try:
            err = json.loads(body_text)
        except Exception:
            err = {"raw": body_text}
        print(f"HTTP {e.code}: {json.dumps(err, indent=2)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Request error: {e}", file=sys.stderr)
        sys.exit(1)


def upload_file(path: str, content_type: str | None = None) -> dict:
    """Upload a local file to Zernio R2 storage. Returns {publicUrl, key}."""
    p = Path(path)
    if not p.exists():
        print(f"File not found: {path}", file=sys.stderr)
        sys.exit(1)

    # Infer content type
    if not content_type:
        ext = p.suffix.lower()
        ct_map = {
            ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".gif": "image/gif", ".webp": "image/webp",
            ".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm",
        }
        content_type = ct_map.get(ext, "application/octet-stream")

    # Get presigned URL
    resp = api("POST", "/media", {"filename": p.name, "contentType": content_type})
    upload_url = resp["uploadUrl"]
    public_url = resp["publicUrl"]

    # Upload to R2
    with open(path, "rb") as f:
        data = f.read()
    req = urllib.request.Request(upload_url, data=data, method="PUT")
    req.add_header("Content-Type", content_type)
    try:
        with urllib.request.urlopen(req, timeout=60):
            pass
    except Exception as e:
        print(f"Upload failed: {e}", file=sys.stderr)
        sys.exit(1)

    return {"publicUrl": public_url, "key": resp.get("key")}


def cmd_accounts(args):
    path = "/accounts"
    if args.platform:
        path += f"?platform={args.platform}"
    data = api("GET", path)
    for a in data.get("accounts", []):
        expires = a.get("tokenExpiresAt", "?")
        expired = ""
        try:
            exp_dt = datetime.fromisoformat(expires.replace("Z", "+00:00"))
            if exp_dt < datetime.now(timezone.utc):
                expired = " [EXPIRED]"
        except Exception:
            pass
        print(f"{a['platform']:12} | {a['username']:28} | id:{a['_id']} | status:{a['platformStatus']}{expired}")


def cmd_upload(args):
    result = upload_file(args.file, args.content_type)
    print(f"publicUrl: {result['publicUrl']}")
    print(f"key:       {result['key']}")


def cmd_publish(args):
    platforms_obj = {
        "platform": args.platform,
        "accountId": args.account_id,
    }
    psd = {}
    if args.title:
        psd["title"] = args.title
    if args.thread:
        psd["isThread"] = True
        psd["threadTweets"] = args.thread
    if psd:
        platforms_obj["platformSpecificData"] = psd

    media = [{"url": u, "type": _infer_media_type(u)} for u in (args.media_url or [])]

    body = {
        "content": args.content,
        "platforms": [platforms_obj],
        "status": "published",
        "scheduledFor": PAST_TS,
    }
    if media:
        body["mediaItems"] = media
    if args.hashtags:
        body["hashtags"] = [f"#{t.lstrip('#')}" for t in args.hashtags]

    resp = api("POST", "/posts", body)
    post = resp.get("post", {})
    pl = (post.get("platforms") or [{}])[0]
    print(f"post_id:       {post.get('_id')}")
    print(f"status:        {post.get('status')}")
    print(f"platform_post: {pl.get('platformPostId', 'pending')}")
    print(f"url:           {pl.get('platformPostUrl', 'pending')}")
    if pl.get("error"):
        print(f"error:         {pl['error']}", file=sys.stderr)


def cmd_draft(args):
    body = {
        "content": args.content,
        "platforms": [{"platform": args.platform, "accountId": args.account_id}],
        "status": "draft",
    }
    resp = api("POST", "/posts", body)
    post = resp.get("post", {})
    print(f"draft_id: {post.get('_id')}")
    print(f"status:   {post.get('status')}")


def cmd_status(args):
    resp = api("GET", f"/posts/{args.id}")
    post = resp.get("post", {})
    print(f"status: {post.get('status')}")
    for pl in post.get("platforms", []):
        print(f"  {pl.get('platform'):12} | {pl.get('status'):10} | postId:{pl.get('platformPostId','none')} | err:{pl.get('error','none')}")


def cmd_list(args):
    path = f"/posts?limit={args.limit}"
    if args.status:
        path += f"&status={args.status}"
    resp = api("GET", path)
    for p in resp.get("posts", []):
        pl = (p.get("platforms") or [{}])[0]
        print(f"{p['_id']} | {p.get('status'):10} | {pl.get('platform','?'):12} | {p.get('content','')[:50]}")
    print(f"Total: {resp.get('pagination',{}).get('total',0)}")


def cmd_delete(args):
    resp = api("DELETE", f"/posts/{args.id}")
    print(resp.get("message", "done"))


def _infer_media_type(url: str) -> str:
    lower = url.lower()
    if any(lower.endswith(x) for x in [".mp4", ".mov", ".webm", ".avi"]):
        return "video"
    return "image"


def main():
    parser = argparse.ArgumentParser(description="Zernio Social API helper")
    sub = parser.add_subparsers(dest="command")

    # accounts
    p_acc = sub.add_parser("accounts")
    p_acc.add_argument("--platform")

    # upload
    p_up = sub.add_parser("upload")
    p_up.add_argument("file")
    p_up.add_argument("--content-type")

    # publish
    p_pub = sub.add_parser("publish")
    p_pub.add_argument("--content", required=True)
    p_pub.add_argument("--platform", required=True)
    p_pub.add_argument("--account-id", required=True)
    p_pub.add_argument("--media-url", action="append")
    p_pub.add_argument("--title")
    p_pub.add_argument("--hashtags", nargs="+")
    p_pub.add_argument("--thread", nargs="+", metavar="TWEET")

    # draft
    p_draft = sub.add_parser("draft")
    p_draft.add_argument("--content", required=True)
    p_draft.add_argument("--platform", required=True)
    p_draft.add_argument("--account-id", required=True)

    # status
    p_status = sub.add_parser("status")
    p_status.add_argument("--id", required=True)

    # list
    p_list = sub.add_parser("list")
    p_list.add_argument("--status")
    p_list.add_argument("--limit", type=int, default=20)

    # delete
    p_del = sub.add_parser("delete")
    p_del.add_argument("--id", required=True)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    cmds = {
        "accounts": cmd_accounts,
        "upload": cmd_upload,
        "publish": cmd_publish,
        "draft": cmd_draft,
        "status": cmd_status,
        "list": cmd_list,
        "delete": cmd_delete,
    }
    cmds[args.command](args)


if __name__ == "__main__":
    main()
