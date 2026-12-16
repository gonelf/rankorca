#!/usr/bin/env python3
"""Generate an MDX article scaffold with frontmatter, structure and FAQ schema.

The scaffold is a skeleton for the agent (or human) to fill with real,
grounded content — it deliberately contains TODO markers, not fake prose.

Examples:
  python3 scaffold.py --keyword "shared inbox for indie developers" --site-name ManyInbox
  python3 scaffold.py --keyword "x" --title "My Title" --out content/blog/my-title.mdx
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "untitled"


def build(args) -> str:
    title = args.title or args.keyword.strip().capitalize()
    slug = args.slug or slugify(args.keyword)
    description = args.description or (
        f"TODO: 140-160 chars. What the reader gets about {args.keyword}, "
        "with the concrete payoff in the first sentence."
    )
    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": "TODO: real question a buyer asks",
                "acceptedAnswer": {"@type": "Answer", "text": "TODO: direct 2-3 sentence answer."},
            }
        ],
    }
    internal = "\n".join(
        f"- TODO internal link {i + 1}: [anchor text](/path/) — only where it genuinely helps the reader"
        for i in range(3)
    )
    return f"""---
title: "{title}"
slug: "{slug}"
description: "{description}"
keyword: "{args.keyword}"
author: "{args.author}"
date: "{args.date}"
draft: true
---

{{/* RankOrca scaffold. Replace every TODO. Delete this comment before publishing.
     Rules: grounded in the real product, no invented stats, cite external claims. */}}

# {title}

TODO: 2-3 sentence direct answer to the search intent. Name who this is for
and the concrete outcome. No throat-clearing, no generic AI opener.

## TODO: first H2 — the core problem or definition

TODO: write from the brief. Short paragraphs. One idea each.

## TODO: H2 — how it works / steps

1. TODO step
2. TODO step
3. TODO step

## TODO: H2 — comparison, cost, or trade-offs (with a real table if data exists)

| Option | TODO | TODO |
| --- | --- | --- |
| TODO | TODO | TODO |

## TODO: H2 — mistakes / what to watch for

TODO: specific, experience-based warnings. This is the E-E-A-T section.

## Where {args.site_name} fits

TODO: honest product mention. What it does for this exact problem, what it
does not do, price if relevant. Link to the product/pricing page once.

### Internal links to place while writing

{internal}

## Frequently asked questions

### TODO: real question a buyer asks?

TODO: direct 2-3 sentence answer.

### TODO: second question?

TODO: direct answer.

<script type="application/ld+json">
{json.dumps(schema, indent=2)}
</script>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keyword", required=True, help="Target keyword")
    ap.add_argument("--title", help="Article title (default: keyword, capitalised)")
    ap.add_argument("--slug", help="URL slug (default: slugified keyword)")
    ap.add_argument("--description", help="Meta description (140-160 chars)")
    ap.add_argument("--site-name", default="your product", help="Product/site name for the product section")
    ap.add_argument("--author", default="", help="Byline author")
    ap.add_argument("--date", default=date.today().isoformat(), help="Publish date YYYY-MM-DD")
    ap.add_argument("--out", help="Output .mdx path (default: ./<slug>.mdx; '-' for stdout)")
    ap.add_argument("--force", action="store_true", help="Overwrite output if it exists")
    args = ap.parse_args()

    content = build(args)
    if args.out == "-":
        sys.stdout.write(content)
        return 0
    out = Path(args.out or f"{args.slug or slugify(args.keyword)}.mdx")
    if out.exists() and not args.force:
        print(f"error: {out} already exists (use --force to overwrite)", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    print(f"Wrote scaffold: {out} ({len(content.split())} words of skeleton)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
