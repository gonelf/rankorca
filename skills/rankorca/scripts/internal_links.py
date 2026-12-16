#!/usr/bin/env python3
"""Find internal-link candidates from a site's sitemap.

Fetches sitemap.xml (following sitemap indexes one level deep), or reads a
local sitemap file, then ranks URLs by how well their path matches the
keyword terms. Stdlib only.

Examples:
  python3 internal_links.py --site https://example.com --keyword "email inbox for indie devs"
  python3 internal_links.py --sitemap ./sitemap.xml --keyword "pricing" --limit 5 --json
"""
import argparse
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

STOPWORDS = {
    "a", "an", "the", "for", "to", "of", "in", "on", "and", "or", "with",
    "how", "what", "best", "vs", "your", "you", "is", "are",
}
USER_AGENT = "RankOrca/0.1 (+https://www.rankorca.com; internal-link finder)"


def fetch(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def parse_sitemap(data: bytes):
    """Return (page_urls, child_sitemap_urls)."""
    root = ET.fromstring(data)
    tag = root.tag.rsplit("}", 1)[-1].lower()
    locs = []
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1].lower() == "loc" and el.text:
            locs.append(el.text.strip())
    if tag == "sitemapindex":
        return [], locs
    return locs, []


def collect_urls(site: str | None, sitemap: str | None, timeout: int) -> list[str]:
    if sitemap:
        if sitemap.startswith(("http://", "https://")):
            data = fetch(sitemap, timeout)
        else:
            with open(sitemap, "rb") as fh:
                data = fh.read()
        pages, children = parse_sitemap(data)
    else:
        base = site.rstrip("/")
        pages, children = [], []
        last_err = None
        for candidate in (f"{base}/sitemap.xml", f"{base}/sitemap_index.xml"):
            try:
                pages, children = parse_sitemap(fetch(candidate, timeout))
                break
            except Exception as err:  # noqa: BLE001 - report the last one
                last_err = err
        else:
            raise SystemExit(f"error: could not fetch a sitemap from {base}: {last_err}")
    for child in children[:20]:
        try:
            child_pages, _ = parse_sitemap(fetch(child, timeout))
            pages.extend(child_pages)
        except Exception as err:  # noqa: BLE001
            print(f"warning: skipped child sitemap {child}: {err}", file=sys.stderr)
    # De-duplicate, keep order.
    seen, out = set(), []
    for url in pages:
        if url not in seen:
            seen.add(url)
            out.append(url)
    return out


def score(url: str, terms: list[str]) -> int:
    path = re.sub(r"^https?://[^/]+", "", url).lower()
    words = set(re.split(r"[^a-z0-9]+", path)) - {""}
    return sum(2 if term in words else 1 for term in terms if term in path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", help="Site base URL; sitemap.xml is fetched from it")
    ap.add_argument("--sitemap", help="Sitemap URL or local file path (overrides --site)")
    ap.add_argument("--keyword", required=True, help="Target keyword / topic to match against")
    ap.add_argument("--limit", type=int, default=10, help="Max candidates to print (default 10)")
    ap.add_argument("--exclude", help="URL to exclude (e.g. the article being written)")
    ap.add_argument("--timeout", type=int, default=20, help="HTTP timeout seconds")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    if not args.site and not args.sitemap:
        ap.error("one of --site or --sitemap is required")

    terms = [t for t in re.split(r"[^a-z0-9]+", args.keyword.lower()) if t and t not in STOPWORDS]
    urls = collect_urls(args.site, args.sitemap, args.timeout)
    if args.exclude:
        urls = [u for u in urls if u.rstrip("/") != args.exclude.rstrip("/")]

    ranked = sorted(
        ({"url": u, "score": score(u, terms)} for u in urls),
        key=lambda r: (-r["score"], r["url"]),
    )
    matches = [r for r in ranked if r["score"] > 0][: args.limit]

    if args.json:
        print(json.dumps({
            "keyword": args.keyword,
            "terms": terms,
            "sitemap_url_count": len(urls),
            "candidates": matches,
        }, indent=2))
    else:
        print(f"Sitemap URLs: {len(urls)}  Keyword terms: {', '.join(terms) or '(none)'}")
        if not matches:
            print("No URL paths match those terms. Link to your homepage, pricing and "
                  "the closest pillar page manually instead of forcing a match.")
        for r in matches:
            print(f"  [{r['score']:>2}] {r['url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
