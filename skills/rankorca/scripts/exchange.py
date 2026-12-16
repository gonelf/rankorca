#!/usr/bin/env python3
"""RankOrca backlink-exchange client (optional paid network).

The exchange server is NOT part of the free skill. This client talks to it
only when RANKORCA_API_URL is set; otherwise every command exits cleanly
with instructions, so the free skill works standalone.

Environment:
  RANKORCA_API_URL   Base URL of the exchange API, e.g. https://www.rankorca.com
  RANKORCA_API_KEY   Member API key (sent as Authorization: Bearer <key>)

Commands:
  register        --site URL --niche TEXT [--email EMAIL] [--forbidden DOMAIN ...]
  request-target  --keyword TEXT [--site URL]   Ask for an assigned link target before writing
  submit-url      --url URL [--target-id ID]    Submit a published article for verification
  status          [--site URL]                  Credits, links given/earned, membership state

Examples:
  RANKORCA_API_URL=https://api.example.com RANKORCA_API_KEY=... \\
    python3 exchange.py request-target --keyword "shared inbox for indie developers"
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request


def api_base() -> str | None:
    base = os.environ.get("RANKORCA_API_URL", "").strip().rstrip("/")
    return base or None


def not_configured() -> int:
    print(
        "RankOrca exchange is not configured (RANKORCA_API_URL is unset).\n"
        "The free skill works without it: research, write and publish as normal,\n"
        "and skip the exchange steps. To join the paid exchange network, set\n"
        "RANKORCA_API_URL and RANKORCA_API_KEY from your member dashboard.",
        file=sys.stderr,
    )
    return 2


def call(method: str, path: str, payload: dict | None = None) -> int:
    base = api_base()
    if not base:
        return not_configured()
    url = f"{base}{path}"
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json", "User-Agent": "RankOrca/0.1"}
    key = os.environ.get("RANKORCA_API_KEY", "").strip()
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="replace")
        print(f"error: {method} {url} -> HTTP {err.code}\n{body}", file=sys.stderr)
        return 1
    except urllib.error.URLError as err:
        print(f"error: could not reach {url}: {err.reason}", file=sys.stderr)
        return 1
    try:
        print(json.dumps(json.loads(body), indent=2))
    except json.JSONDecodeError:
        print(body)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("register", help="Register a site with the exchange")
    p.add_argument("--site", required=True, help="Site URL to register")
    p.add_argument("--niche", required=True, help="Niche / category, e.g. 'indie SaaS tools'")
    p.add_argument("--email", help="Contact email")
    p.add_argument("--forbidden", action="append", default=[],
                   help="Domain you never want links from/to (repeatable)")

    p = sub.add_parser("request-target", help="Request an assigned link target before writing")
    p.add_argument("--keyword", required=True, help="Article keyword, for relevance matching")
    p.add_argument("--site", help="Your site URL (if you have several)")

    p = sub.add_parser("submit-url", help="Submit a published article URL for verification")
    p.add_argument("--url", required=True, help="Published article URL containing the assigned link")
    p.add_argument("--target-id", help="Assignment ID returned by request-target")

    p = sub.add_parser("status", help="Membership, credits and link status")
    p.add_argument("--site", help="Your site URL (if you have several)")

    args = ap.parse_args()

    if args.command == "register":
        return call("POST", "/v1/exchange/register", {
            "site_url": args.site, "niche": args.niche,
            "email": args.email, "forbidden_domains": args.forbidden,
        })
    if args.command == "request-target":
        return call("POST", "/v1/exchange/request-target", {
            "keyword": args.keyword, "site_url": args.site,
        })
    if args.command == "submit-url":
        return call("POST", "/v1/exchange/submit-url", {
            "article_url": args.url, "target_id": args.target_id,
        })
    if args.command == "status":
        path = "/v1/exchange/status"
        if args.site:
            from urllib.parse import quote
            path += f"?site_url={quote(args.site, safe='')}"
        return call("GET", path)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
