# Backlink exchange rules (paid network — optional)

The free skill writes and publishes articles. The exchange is a separate paid
membership ($39–49/mo planned) that adds backlinks from other members' sites.
These rules are what the skill must follow when — and only when — the user is
a member (`exchange.member: true` in `.rankorca.json` and
`RANKORCA_API_URL`/`RANKORCA_API_KEY` set).

## How it works

- Members' articles carry contextual links to other members. You give links
  through articles you publish; you receive links from articles other members
  publish. Target: 3–5 received per month, up to 5 given.
- Matching is **ABC**: you link to member B, member C links to you. **Never a
  direct reciprocal swap** (A↔B), and no reverse path opens for 3 months.
  The server assigns targets; the skill never picks its own exchange partner.
- The skill requests an assigned target **before writing**
  (`exchange.py request-target`) so the link is inserted contextually while
  drafting, not bolted on after.
- After publishing, the skill submits the article URL
  (`exchange.py submit-url`). The server verifies the link is live before
  credits are granted.

## Give-first and credits

- New members publish 2–3 giving links before receiving any. This keeps the
  network stocked and filters out extract-only joiners.
- Credits are granted only after a submitted link stays live for the
  verification window. Removing a link claws the credit back; repeat removal
  suspends the site.
- Links must be editorial and contextual: inside the article body, relevant
  to the surrounding text, normal anchor text. No footer/sidebar links, no
  exact-match anchor stuffing, no hidden links.

## Quality gate

- Sites are approved before joining: indexed, real product/business, niche
  relevance to other members. AI-slop farms, expired-domain shells, gambling/
  adult/CBD and pure affiliate sites are rejected.
- Forbidden domains: members list competitors or sites they never want links
  from or to; the server honours the list in matching.

## Honesty / policy risk — say this plainly

- This is a link exchange. Google's spam policies treat coordinated link
  schemes, including excessive reciprocation, as a violation that can lead to
  ranking demotion or manual action. ABC matching and contextual placement
  reduce the footprint; they do not make it policy-compliant.
- The skill must state this risk to the user before they join, and never
  promise rankings, Domain Rating gains, or "safe" links.
- Exchange links should be a minority of a site's link profile. If a user
  wants links with zero policy risk, the answer is outreach and genuinely
  citable content, not this network.
