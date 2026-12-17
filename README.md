# RankOrca

A free agent skill that turns your coding agent into your SEO operator.

You already pay for Claude Code / Codex. RankOrca teaches that agent to:

1. Research buyer-intent keywords you can actually win (no Ahrefs subscription).
2. Check you are not cannibalising your own pages.
3. Write grounded articles — real product details, internal links, citations,
   FAQ schema, no AI-slop filler phrases.
4. Publish to your repo as MDX, to your CMS via webhook, or as a draft file.
5. Run a weekly loop: what to write next, what to fix, what is gaining impressions.

No $99/month content tool. Your agent, your subscription, your repo.

## Install

```bash
npx skills add gonelf/rankorca
```

Manual install — copy the skill into your project:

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

## Proof

Built and dogfooded in public. The first article produced with this workflow
is live on the author's own product:
[Gmail "Send mail as" ends January 2027](https://getmanyinbox.com/guides/gmail-send-mail-as-ending/)
— keyword research, writing, internal linking and QA checks all run through
the skill. The draft is in `examples/manyinbox-gmail-send-as.mdx`.

## Honest limits

- **SEO is slow.** Indexing 1–2 weeks, impressions 3–6, rankings and
  AI-search citations 6–12 weeks on winnable keywords. Anyone promising
  faster is selling something.
- **Your agent writes, you review.** The first articles always get human
  review. The pre-publish checker catches structure and slop phrases; it
  cannot catch a wrong claim about your product — that is on the brief and
  your read-through.
- **Articles are not the whole game.** Rankings also need links and a site
  worth linking to. This skill handles the content side properly; it does
  not promise rankings.

## What's in here

```
skills/rankorca/
  SKILL.md                  the workflow your agent follows
  scripts/
    init_config.py          create/show .rankorca.json
    internal_links.py       sitemap -> internal-link candidates + cannibalization check
    scaffold.py             MDX article skeleton with frontmatter + FAQ schema
    check_article.py        pre-publish QA (words, headings, links, meta, slop phrases)
    gsc_pull.py             Search Console pull (read-only) -> weekly action buckets
  references/
    article-quality.md      hard rules for every article
    keyword-research.md     winnable keywords without paid APIs
    gsc-setup.md            5-minute service-account setup for the GSC pull
examples/                   sample articles + checker output
landing/                    rankorca.com landing page
```

## Roadmap

- [x] Free skill v0: research → write → check → publish (MDX/webhook/draft)
- [x] **Direct Google Search Console pull** — shipped: `scripts/gsc_pull.py`, read-only service account, weekly loop runs on your real data (setup: `references/gsc-setup.md`) — read-only via a service account you add to your property; weekly loop starts from your real data: low-CTR pages get title/meta fixes, positions 8–20 get expansions, queries with impressions but no page become new articles. No manual CSV export.
- [ ] More publish targets (WordPress, Ghost, Webflow)
- [ ] Hosted version for non-devs (we run the pipeline, you approve)

## Status

v0, free and MIT licensed. Issues and PRs welcome — especially real
articles it produced for your product, good or bad.
