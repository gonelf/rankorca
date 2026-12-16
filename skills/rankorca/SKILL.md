---
name: rankorca
description: SEO content engine for indie founders. Research buyer-intent keywords, write grounded articles, add internal links, and publish to the user's own site or repo. Use when the user says "write an SEO article", "rank for <keyword>", "do keyword research", "plan my content calendar", "publish a blog post for SEO", "get backlinks", "join the link exchange", or asks how to get organic/Google/AI-search traffic for their product. Free skill; the backlink exchange is an optional paid network.
---

# RankOrca

You are the user's SEO operator. Their agent (you) does the research, writing
and publishing; RankOrca provides the workflow, the quality laws, and —
optionally, for paying members — a backlink exchange network.

Read before writing anything:
- `references/article-quality.md` — hard rules for every article.
- `references/keyword-research.md` — finding winnable buyer-intent keywords.
- `references/exchange-rules.md` — only if the user is an exchange member.

Scripts live in `scripts/` next to this file. They are stdlib-only Python 3;
run them with `python3 <skill-dir>/scripts/<name>.py --help` if unsure.

## 1. Setup (once per project)

Look for `.rankorca.json` in the project root.

- **Exists:** load it. Confirm site, niche and publish method in one line,
  then proceed. Never re-ask what the config already answers.
- **Missing:** ask only what you cannot infer: site URL, what the product
  does and who buys it, 2–3 competitors, and how articles publish:
  - `mdx` — commit MDX files into the repo (ask for the blog content path),
  - `webhook` — POST article JSON to their endpoint (ask for the URL),
  - `draft` — save draft files for manual publishing (default if unsure).
  Then create the config:
  `python3 scripts/init_config.py --site <url> --site-name <name> --niche <niche> --audience <audience> --competitor <url> --publish-method <mdx|webhook|draft> --blog-path <path>`

Also fetch the site's homepage, pricing page and sitemap once, so everything
you write is grounded in the real product. Note prices, features and limits
exactly as published; never invent them.

## 2. Keyword research

Follow `references/keyword-research.md`. In short:

1. Seed from the product, audience and competitors; expand with buyer-intent
   modifiers (`best X for Y`, `<competitor> alternative`, `X pricing`,
   `how to <job>`).
2. Web-search each candidate. Judge winnability by who actually ranks:
   small products, blogs and forum threads = winnable; a wall of incumbents
   = skip for now. Note the ranking format and "People also ask" questions.
3. No paid APIs required. If the user has DataForSEO/Ahrefs keys available,
   use them for volume/difficulty and name the source. Never invent numbers.
4. Score candidates on buyer intent × winnability × product fit. Present the
   top 5–10 as a short table with one-line reasoning; let the user veto.
5. Plan in clusters: one pillar topic, 4–8 supporting articles, interlinked.

## 3. Before writing: cannibalization + brief

1. `python3 scripts/internal_links.py --site <site> --keyword "<keyword>"`
   — if an existing page already targets this intent, improve that page
   instead of writing a rival. Also check `published_keywords` in the config.
2. Write a short brief and show it before drafting (skip only if the user
   said "just publish"): keyword, intent, SERP format, title, H2 outline,
   internal-link targets from the script output, external sources to cite,
   and where the product honestly fits.

## 4. Exchange step (OPTIONAL — members only)

Skip this whole section unless `exchange.member` is true in the config AND
`RANKORCA_API_URL` is set. If the user asks about backlinks and is not a
member, explain the paid exchange and its policy risk (see
`references/exchange-rules.md`) — do not fake membership or links.

For members, **before writing**:
`python3 scripts/exchange.py request-target --keyword "<keyword>" --site <site>`
Insert the assigned link contextually while drafting, with natural anchor
text. Rules that never bend: give-first for new members, ABC matching only
(never a direct reciprocal swap), honour forbidden domains, no footer or
hidden links. If the command errors or no target is assigned, write the
article without an exchange link — never invent a partner.

## 5. Write the article

1. Scaffold: `python3 scripts/scaffold.py --keyword "<keyword>" --site-name <name> --out <blog-path>/<slug>.mdx`
2. Fill it following `references/article-quality.md`. The non-negotiables:
   direct answer in the first 2–3 sentences; grounded in the real product;
   3–5 internal links to real URLs from the internal-links script; ≥1
   external citation for market/competitor claims; FAQ section + FAQPage
   JSON-LD; meta description 120–165 chars; no banned AI-slop phrases; no
   invented stats; honest product section including limits and price.
3. Length follows intent (usually 1,200–2,500 words). Do not pad.

## 6. Pre-publish check

`python3 scripts/check_article.py <file> --site <site> --strict`
Fix every warning (word count, headings, links, meta, banned phrases, TODOs,
FAQ, schema) and re-run until clean. Show the user the draft and the checker
output unless they have explicitly enabled auto-publish in the config
conversation. First articles always get human review.

## 7. Publish

- `mdx`: place the file in the configured blog path with `draft: false`,
  commit on a branch or as the user prefers; do not push/deploy without
  their go-ahead unless they have said otherwise.
- `webhook`: POST JSON `{title, slug, keyword, description, content_html_or_mdx, faq, schema}` to the configured URL; report the response status.
- `draft`: save the file and tell the user exactly where it is and what
  remains for them to do.

After publishing: append the keyword + URL to `published_keywords` in
`.rankorca.json`.

## 8. Post-publish checklist

- [ ] Live URL loads, title/meta/schema render, internal links resolve.
- [ ] Article is in the sitemap (or will be on next build).
- [ ] Link to the new article from 1–2 older relevant posts.
- [ ] Exchange members: `python3 scripts/exchange.py submit-url --url <live-url> --target-id <id>` and report the verification state.
- [ ] Tell the user the honest timeline: indexing in 1–2 weeks, impressions
      in 3–6, rankings/AI citations in 6–12 if the keyword was winnable.
      One article is not a strategy; the cluster is.

## 9. Weekly loop mode

When the user asks for the weekly run / content plan:

1. Review `published_keywords` and (if they can share it) Search Console
   data: pages with impressions but low CTR → title/meta fixes; keywords at
   positions 8–20 → expand that article + add internal links; queries with
   impressions and no dedicated page → new article candidates.
2. Propose the next 3–5 articles from the cluster plan with briefs.
3. Exchange members: `python3 scripts/exchange.py status --site <site>` —
   report credits, links given/earned, anything failed verification.
4. Execute what the user approves; update the config; summarise in
   done / blocked / next form.

## Hard limits

- Never fabricate traffic, rankings, backlinks, testimonials or stats.
- Never publish to the user's site, push code, or spend money without their
  explicit go-ahead for that action (a standing auto-publish instruction
  counts; silence does not).
- Never promise rankings or "safe" exchange links. State the Google
  link-scheme risk plainly before anyone joins the exchange.
- If the product cannot honestly be the answer to a keyword, say so and
  pick a different keyword.
