# RankOrca

A free agent skill that turns your coding agent into your SEO operator —
plus an optional paid backlink exchange for when articles alone aren't enough.

You already pay for Claude Code / Codex. RankOrca teaches that agent to:

1. Research buyer-intent keywords you can actually win (no Ahrefs subscription).
2. Check you are not cannibalising your own pages.
3. Write grounded articles — real product details, internal links, citations,
   FAQ schema, no AI-slop filler phrases.
4. Publish to your repo as MDX, to your CMS via webhook, or as a draft file.
5. Run a weekly loop: what to write next, what to fix, what is gaining impressions.

## Install

With the skills CLI (once published):

```bash
npx skills add gonelf/rankorca
```

Manual install today — copy the skill into your project:

```bash
mkdir -p .claude/skills
cp -r skills/rankorca .claude/skills/
```

(Codex and other agents that read `SKILL.md` skills work the same way —
point them at `skills/rankorca/`.)

Requirements: Python 3.10+ for the helper scripts (stdlib only, nothing to
`pip install`).

## Quickstart

Then just ask your agent:

> "Use RankOrca. My site is https://example.com, I sell X to Y.
> Find 10 keywords I can win and write the first article as a draft."

> "Plan a content cluster around <topic> and brief the first three articles."

> "Run the weekly RankOrca loop."

First run creates `.rankorca.json` (site, niche, competitors, publish
method) so you only answer setup questions once.

## Free skill vs paid exchange

| | Free skill | Exchange membership (planned $39–49/mo) |
| --- | --- | --- |
| Keyword research | ✅ your agent + web search | ✅ |
| Article writing/publishing | ✅ your agent, your site | ✅ |
| Internal linking, schema, QA checker | ✅ | ✅ |
| Backlinks from other members' sites | ❌ | ✅ 3–5/month target |
| Link matching, verification, credits | ❌ | ✅ server-side |

Articles without backlinks often stall. The exchange is the part you cannot
DIY: members' articles link to each other contextually, matched ABC-style
(you link to B, C links to you — never a direct swap), give-first for new
members, every placement verified by crawler before credits count.

The skill already contains the exchange client hooks
(`skills/rankorca/scripts/exchange.py`). They stay dormant until you join
and set `RANKORCA_API_URL` + `RANKORCA_API_KEY`; without them the free
skill works standalone and the exchange steps are skipped cleanly.

## Honest limits

- **SEO is slow.** Indexing 1–2 weeks, impressions 3–6, rankings and
  AI-search citations 6–12 weeks on winnable keywords. Anyone promising
  faster is selling something.
- **The exchange is a link exchange.** Google's spam policies treat
  coordinated link schemes as a violation; ABC matching and contextual
  placement reduce the footprint but do not make it policy-compliant.
  Exchange links should be a minority of your link profile. We will never
  promise rankings or "safe" links.
- **Quality is gated.** Sites are approved before joining the exchange
  (indexed, real business, niche-relevant). Slop farms get rejected, which
  is the point.
- **Your agent writes, you review.** The first articles always get human
  review. The pre-publish checker catches structure and slop phrases; it
  cannot catch a wrong claim about your product — that is on the brief and
  your read-through.

## What's in here

```
skills/rankorca/
  SKILL.md                  the workflow your agent follows
  scripts/
    init_config.py          create/show .rankorca.json
    internal_links.py       sitemap -> internal-link candidates + cannibalization check
    scaffold.py             MDX article skeleton with frontmatter + FAQ schema
    check_article.py        pre-publish QA (words, headings, links, meta, slop phrases)
    exchange.py             paid-network client (dormant without RANKORCA_API_URL)
  references/
    article-quality.md      hard rules for every article
    keyword-research.md     winnable keywords without paid APIs
    exchange-rules.md       give-first, ABC matching, policy risk
examples/                   sample scaffold + checker output
```

## Roadmap

- [x] Free skill v0: research → write → check → publish (MDX/webhook/draft)
- [ ] Exchange server: registration, ABC matching, verification crawler, credits
- [ ] Founding cohort: first ~30 approved indie sites, give-first
- [ ] Search Console integration for the weekly loop
- [ ] Hosted autopilot for non-devs (we run the pipeline, you approve)
- [ ] Directory-submission bundle for extra legitimate links

## Status

v0, pre-launch. Name and pricing are tentative. The exchange server does not
exist yet — the client hooks and rules are here so the skill is ready when it
does, and so you can read exactly what you would be joining.
