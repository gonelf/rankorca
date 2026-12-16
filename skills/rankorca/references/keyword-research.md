# Keyword research without paid APIs

Default path uses the agent's own web search. Optional: if the user has
DataForSEO or Ahrefs keys in their environment, use them for volume/difficulty
and say which source the numbers came from. Never invent volume numbers.

## Finding candidates

1. **Seed from the product**: what it is, who it is for, what it replaces.
   e.g. ManyInbox → "shared inbox", "multiple email domains one inbox",
   "support email for indie developers".
2. **Buyer-intent modifiers** (these convert; informational fluff does not):
   `best <category> for <audience>`, `<competitor> alternative`,
   `<category> pricing`, `how to <job the product does>`, `<tool A> vs <tool B>`,
   `<category> for <niche>`.
3. **SERP check each candidate** with web search:
   - Who ranks? If page one is all DR-80 incumbents and Wikipedia, a new site
     will not win it this quarter. Prefer SERPs with small products, blogs,
     Reddit/forum threads, or outdated posts.
   - What format ranks? Listicle / how-to / comparison / landing page.
   - Are there ads and shopping results? Ads mean commercial intent.
   - "People also ask" questions become H2s and FAQ entries.
4. **Competitor gap**: search each competitor's name + "alternative", and
   check which of their blog topics get cited in AI answers / roundups you
   are missing from.
5. **Cluster, don't scatter**: pick one pillar topic, plan 4–8 supporting
   articles around it, interlink them. Topical depth beats 30 unrelated posts.

## Scoring (no volume data)

Rate each candidate 1–5 on: buyer intent, winnability (SERP weakness),
product fit (can we honestly be the answer?). Plan the highest total first.
Record the reasoning in the brief so the user can veto with context.

## Cannibalization check (mandatory before writing)

- Run `scripts/internal_links.py --site <site> --keyword "<keyword>"` and
  eyeball the matches: if an existing page already targets this intent,
  improve that page instead of writing a rival.
- Check `published_keywords` in `.rankorca.json` and the blog directory for
  near-duplicate titles.
