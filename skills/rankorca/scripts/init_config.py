#!/usr/bin/env python3
"""Create or show the RankOrca project config (.rankorca.json).

The skill reads this file at the start of every run so the user only answers
setup questions once. Stdlib only.

Examples:
  python3 init_config.py --site https://example.com --niche "indie SaaS" \
      --publish-method mdx --blog-path content/blog --competitor https://rival.com
  python3 init_config.py --show
"""
import argparse
import json
import sys
from pathlib import Path

DEFAULT_PATH = ".rankorca.json"
PUBLISH_METHODS = ("mdx", "webhook", "draft")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=DEFAULT_PATH, help=f"Config path (default {DEFAULT_PATH})")
    ap.add_argument("--show", action="store_true", help="Print existing config and exit")
    ap.add_argument("--site", help="Site URL, e.g. https://example.com")
    ap.add_argument("--site-name", help="Product/site name")
    ap.add_argument("--niche", help="Niche in plain words, e.g. 'email tools for indie developers'")
    ap.add_argument("--audience", help="Who buys, e.g. 'indie founders with several products'")
    ap.add_argument("--competitor", action="append", default=[], help="Competitor URL (repeatable)")
    ap.add_argument("--publish-method", choices=PUBLISH_METHODS,
                    help="mdx = commit MDX in repo, webhook = POST article JSON, draft = save file only")
    ap.add_argument("--blog-path", help="Repo path for posts (mdx) or drafts (draft)")
    ap.add_argument("--webhook-url", help="Webhook endpoint (webhook method)")
    ap.add_argument("--language", default="English (US)", help="Article language")
    ap.add_argument("--region", default="United States", help="Keyword region")
    ap.add_argument("--banned-phrase", action="append", default=[],
                    help="Phrase the writer must never use (repeatable)")
    ap.add_argument("--forbidden-domain", action="append", default=[],
                    help="Exchange: domain you never want links from/to (repeatable)")
    ap.add_argument("--force", action="store_true", help="Overwrite existing config")
    args = ap.parse_args()

    path = Path(args.config)
    if args.show:
        if not path.exists():
            print(f"No config at {path}. Run init_config.py --site ... to create one.", file=sys.stderr)
            return 1
        print(path.read_text(encoding="utf-8"))
        return 0

    if not args.site:
        ap.error("--site is required (or use --show)")
    if path.exists() and not args.force:
        print(f"error: {path} already exists (use --force to overwrite, --show to view)", file=sys.stderr)
        return 1
    if args.publish_method == "webhook" and not args.webhook_url:
        ap.error("--webhook-url is required with --publish-method webhook")

    config = {
        "site_url": args.site.rstrip("/"),
        "site_name": args.site_name or "",
        "niche": args.niche or "",
        "audience": args.audience or "",
        "competitors": args.competitor,
        "publish_method": args.publish_method or "draft",
        "blog_path": args.blog_path or "content/blog",
        "webhook_url": args.webhook_url or "",
        "language": args.language,
        "keyword_region": args.region,
        "banned_phrases": args.banned_phrase,
        "exchange": {
            "member": False,
            "forbidden_domains": args.forbidden_domain,
            "note": "Set member=true only after joining the paid exchange and setting RANKORCA_API_URL/RANKORCA_API_KEY.",
        },
        "published_keywords": [],
    }
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}:")
    print(json.dumps(config, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
