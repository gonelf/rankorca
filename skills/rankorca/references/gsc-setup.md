# Search Console pull — one-time setup (about 5 minutes)

RankOrca reads your Search Console data through a **service account**: a
robot email you add to your property with read-only access. No password
sharing, no OAuth consent screen, and you can revoke it any time by removing
that email from the property.

1. Go to [Google Cloud Console](https://console.cloud.google.com/), create a
   project (any name, e.g. `rankorca-gsc`). No billing account needed.
2. **APIs & Services → Library** → search **Google Search Console API** →
   **Enable**.
3. **IAM & Admin → Service Accounts → Create service account** (name it
   `rankorca-reader`). Skip the optional role/access steps — it needs no
   project roles.
4. Open the new service account → **Keys → Add key → Create new key → JSON**.
   A key file downloads. Keep it out of git (add it to `.gitignore`); anyone
   with the file can read the Search Console data you grant it.
5. Copy the service account's email (looks like
   `rankorca-reader@<project>.iam.gserviceaccount.com`).
6. In [Search Console](https://search.google.com/search-console), open your
   property → **Settings → Users and permissions → Add user** → paste that
   email → permission **Restricted** (read-only) → Add.
7. Run the pull:

   ```bash
   GOOGLE_APPLICATION_CREDENTIALS=~/path/to/key.json \
     python3 scripts/gsc_pull.py
   ```

   The property is derived from `site_url` in `.rankorca.json` as a domain
   property (`sc-domain:example.com`). If your property is a URL-prefix
   property instead, pass it explicitly:
   `--property https://example.com/` — or set `"gsc_property"` in
   `.rankorca.json` once.

What comes back, for the last 28 days of finalised data:

- **Low CTR** — page 1–2 rankings under 2% CTR: title/meta fixes.
- **Striking distance** — average position 8–20: expand + internal links.
- **No dedicated page** — queries where only your homepage ranks: the next
  articles to write.

Common errors: `403` usually means step 6 was skipped, the wrong property
was queried, or the API (step 2) is not enabled yet — give it a few minutes
after enabling. The script only ever requests the
`webmasters.readonly` scope; it cannot change anything in your account.
