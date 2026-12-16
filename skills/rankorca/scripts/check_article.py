#!/usr/bin/env python3
"""Pre-publish checker for a Markdown/MDX/HTML article draft.

Checks: word count, heading structure, internal/external links, meta
description length, banned AI-slop phrases, TODO leftovers, FAQ section and
FAQ/Article schema presence. Warnings by default; --strict makes warnings fail.

Examples:
  python3 check_article.py draft.mdx --site https://example.com
  python3 check_article.py draft.md --min-words 1200 --strict --json
"""
import argparse
import json
import re
import sys
from pathlib import Path

BANNED_PHRASES = [
    "in today's fast-paced world", "in the ever-evolving", "delve into",
    "it's important to note", "when it comes to", "game-changer",
    "game changer", "unlock the power", "leverage the power", "furthermore,",
    "moreover,", "in conclusion,", "whether you're a", "look no further",
    "elevate your", "supercharge your", "seamlessly", "cutting-edge",
    "revolutionize", "harness the power", "a testament to", "plays a crucial role",
    "navigating the", "landscape of", "dive deep", "deep dive into",
]


def parse_frontmatter(text: str):
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].splitlines():
                m = re.match(r"^([A-Za-z0-9_-]+):\s*[\"']?(.*?)[\"']?\s*$", line)
                if m:
                    meta[m.group(1).lower()] = m.group(2)
            return meta, text[end + 4:]
    return meta, text


def find_links(body: str):
    md = re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", body)
    html = re.findall(r"""<a\s[^>]*href=["']([^"']+)["']""", body, flags=re.I)
    return md + html


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="Article file (.md, .mdx or .html)")
    ap.add_argument("--site", help="Your site base URL, to classify internal vs external links")
    ap.add_argument("--min-words", type=int, default=800, help="Minimum body words (default 800)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if any warning fires")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"error: no such file: {path}", file=sys.stderr)
        return 2
    raw = path.read_text(encoding="utf-8", errors="replace")
    meta, body = parse_frontmatter(raw)

    # Strip code fences, MDX comments and the JSON-LD block before counting.
    prose = re.sub(r"```.*?```", " ", body, flags=re.S)
    prose = re.sub(r"\{/\*.*?\*/\}", " ", prose, flags=re.S)
    prose = re.sub(r"<script.*?</script>", " ", prose, flags=re.S | re.I)
    words = len(re.findall(r"[A-Za-z0-9']+", re.sub(r"[#>*_`\[\]()|-]", " ", prose)))

    h1 = re.findall(r"^#\s+.+", body, flags=re.M) + re.findall(r"<h1[\s>]", body, flags=re.I)
    h2 = re.findall(r"^##\s+.+", body, flags=re.M) + re.findall(r"<h2[\s>]", body, flags=re.I)

    links = [l for l in find_links(body) if not l.startswith(("#", "mailto:"))]
    site_host = re.sub(r"^https?://", "", args.site or "").rstrip("/")
    internal, external = [], []
    for link in links:
        if link.startswith("/") or (site_host and site_host in link):
            internal.append(link)
        elif link.startswith(("http://", "https://")):
            external.append(link)
        else:
            internal.append(link)

    description = meta.get("description", "")
    lowered = prose.lower()
    banned = [p for p in BANNED_PHRASES if p in lowered]
    todos = len(re.findall(r"\bTODO\b", raw))
    has_faq = bool(re.search(r"frequently asked questions|^##\s+faq\b", body, flags=re.I | re.M))
    has_schema = "application/ld+json" in raw and bool(
        re.search(r'"@type"\s*:\s*"(FAQPage|Article|BlogPosting)"', raw)
    )

    checks = []

    def check(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    check("word_count", words >= args.min_words, f"{words} words (min {args.min_words})")
    check("single_h1", len(h1) == 1, f"{len(h1)} H1 heading(s)")
    check("h2_structure", len(h2) >= 3, f"{len(h2)} H2 heading(s)")
    check("internal_links", 3 <= len(internal) <= 8, f"{len(internal)} internal link(s), want 3-8")
    check("external_citations", len(external) >= 1, f"{len(external)} external link(s), want >=1 citation")
    check("meta_description", 120 <= len(description) <= 165,
          f"{len(description)} chars, want 120-165" if description else "missing description in frontmatter")
    check("title", bool(meta.get("title")), meta.get("title") or "missing title in frontmatter")
    check("banned_phrases", not banned, ", ".join(banned) if banned else "none found")
    check("no_todos", todos == 0, f"{todos} TODO marker(s) left")
    check("faq_section", has_faq, "present" if has_faq else "no FAQ section found")
    check("schema", has_schema, "FAQ/Article JSON-LD present" if has_schema else "no FAQ/Article JSON-LD found")

    failed = [c for c in checks if not c["ok"]]
    if args.json:
        print(json.dumps({"file": str(path), "words": words, "checks": checks,
                          "passed": len(checks) - len(failed), "failed": len(failed)}, indent=2))
    else:
        for c in checks:
            print(f"  {'PASS' if c['ok'] else 'WARN'}  {c['check']:<20} {c['detail']}")
        print(f"{len(checks) - len(failed)}/{len(checks)} checks passed for {path}")
    return 1 if (failed and args.strict) else 0


if __name__ == "__main__":
    raise SystemExit(main())
