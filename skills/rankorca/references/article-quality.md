# Article quality laws

These are hard rules, not style suggestions. An article that breaks one gets
rewritten before publishing, however good the rest is.

## Grounding

1. **No invented stats, customers, prices or features.** Every number about
   the user's product comes from their site, their config, or their mouth.
   Every external claim gets a citation link to the source you actually read.
2. **Read the product before writing about it.** Fetch the homepage, pricing
   and relevant feature pages. If the article could be about any competitor
   with the name swapped, it is not grounded enough.
3. **Say what the product does not do** when a reader would assume it does.
   Honest limits convert better than inflated claims and survive scrutiny.

## Search intent

4. **Answer the query in the first 2–3 sentences.** Then expand. Readers and
   AI answer engines both reward the direct answer up top.
5. **Match the format the SERP rewards** (listicle, how-to, comparison,
   definition) unless you have a specific reason to differ — note the reason
   in the brief.
6. **One article, one primary keyword, one intent.** If two planned articles
   would satisfy the same search, merge them. Cannibalization is checked
   against the sitemap and `published_keywords` before writing.

## Structure

7. H1 = title. H2s map to the sub-questions behind the query. H3s only where
   an H2 genuinely splits.
8. Short paragraphs (1–3 sentences), lists where the content is a list, a
   table only when there is real comparative data.
9. FAQ section with 3–5 questions buyers actually ask, answered directly in
   2–3 sentences each, mirrored in FAQPage JSON-LD.
10. Meta title ≤ 60 chars where possible; meta description 120–165 chars with
    the concrete payoff first.

## Links

11. **3–5 internal links** to genuinely relevant existing pages (found via
    `scripts/internal_links.py`, not invented URLs). Anchor text describes
    the destination; never "click here".
12. **At least one external citation** for any factual claim about the market,
    a competitor, or a statistic.
13. One product/pricing link in the product section. Not five. The article is
    not an ad; the CTA is earned by being useful first.

## Voice

14. Concrete over abstract: prices, steps, names, numbers, examples from the
    product's real use.
15. Banned unless the user overrides in config: "in today's fast-paced
    world", "delve", "game-changer", "unlock the power", "seamlessly",
    "cutting-edge", "it's important to note", "when it comes to",
    "furthermore/moreover" paragraph openers, "in conclusion". The checker
    (`scripts/check_article.py`) enforces the list.
16. No formulaic section endings ("By following these steps, you can…").
    End sections on the last useful fact.
17. Feedback rule: when the user corrects a sentence, save the underlying
    rule to `banned_phrases`/writing notes in `.rankorca.json` so the next
    article inherits it.

## Length

18. As long as the intent needs, no longer. Most buyer-intent articles land
    at 1,200–2,500 words. Padding to 4,500 words is a competitor's marketing
    claim, not a ranking factor. The checker default minimum is 800.
