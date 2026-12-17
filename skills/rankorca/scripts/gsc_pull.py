#!/usr/bin/env python3
"""Pull Google Search Console data (read-only) and turn it into weekly actions.

Auth is a Google service account: create one, add its email as a Restricted
user on the Search Console property, download its JSON key, and point this
script at it. No OAuth dance, no login sharing, read-only scope only.
Setup steps: references/gsc-setup.md

Stdlib only. Signing the service-account JWT uses the `openssl` binary
(present on macOS and virtually every Linux) so nothing needs pip install.

Examples:
  # Live pull, property derived from .rankorca.json site_url
  GOOGLE_APPLICATION_CREDENTIALS=~/gsc-key.json python3 gsc_pull.py

  # Explicit property (domain property or URL-prefix property)
  python3 gsc_pull.py --credentials ~/gsc-key.json --property sc-domain:example.com
  python3 gsc_pull.py --credentials ~/gsc-key.json --property https://example.com/

  # Offline: analyse rows saved earlier (or a fixture) without any auth
  python3 gsc_pull.py --input rows.json --format json

Output buckets (the weekly loop):
  1. Low CTR     - impressions but few clicks: title/meta fixes
  2. Striking    - average position 8-20: expand the page, add internal links
  3. No page     - impressions where only the homepage (or nothing dedicated)
                   ranks: next article candidates
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query"


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def sign_rs256(signing_input: bytes, private_key_pem: str) -> bytes:
    """RS256-sign with openssl; the key only ever touches a 0600 temp file."""
    fd, key_path = tempfile.mkstemp(prefix="rankorca-gsc-", suffix=".pem")
    try:
        os.write(fd, private_key_pem.encode())
        os.close(fd)
        os.chmod(key_path, 0o600)
        proc = subprocess.run(
            ["openssl", "dgst", "-sha256", "-sign", key_path],
            input=signing_input, capture_output=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"openssl signing failed: {proc.stderr.decode(errors='replace').strip()}")
        return proc.stdout
    finally:
        try:
            os.unlink(key_path)
        except OSError:
            pass


def service_account_token(creds: dict) -> str:
    now = int(time.time())
    header = {"alg": "RS256", "typ": "JWT"}
    claims = {
        "iss": creds["client_email"],
        "scope": SCOPE,
        "aud": creds.get("token_uri", TOKEN_URL),
        "iat": now,
        "exp": now + 3600,
    }
    signing_input = f"{b64url(json.dumps(header).encode())}.{b64url(json.dumps(claims).encode())}".encode()
    jwt = signing_input.decode() + "." + b64url(sign_rs256(signing_input, creds["private_key"]))
    body = urllib.parse.urlencode({
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
        "assertion": jwt,
    }).encode()
    req = urllib.request.Request(claims["aud"], data=body,
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)["access_token"]


def fetch_rows(token: str, property_id: str, start: str, end: str, row_limit: int) -> list:
    rows, start_row = [], 0
    url = API.format(site=urllib.parse.quote(property_id, safe=""))
    while True:
        payload = {
            "startDate": start, "endDate": end,
            "dimensions": ["query", "page"],
            "rowLimit": min(row_limit - len(rows), 25000),
            "startRow": start_row,
            "dataState": "final",
        }
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                page = json.load(resp).get("rows", [])
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:500]
            raise RuntimeError(f"Search Console API {e.code} for property {property_id!r}: {detail}") from e
        rows.extend(page)
        if len(page) < payload["rowLimit"] or len(rows) >= row_limit:
            return rows[:row_limit]
        start_row += len(page)


def normalise(raw_rows: list) -> list:
    """Accept API rows ({keys:[query,page],...}) or plain dicts."""
    out = []
    for r in raw_rows:
        if "keys" in r:
            query, page = (r["keys"] + ["", ""])[:2]
        else:
            query, page = r.get("query", ""), r.get("page", "")
        out.append({
            "query": query, "page": page,
            "clicks": float(r.get("clicks", 0)),
            "impressions": float(r.get("impressions", 0)),
            "ctr": float(r.get("ctr", 0)),
            "position": float(r.get("position", 0)),
        })
    return out


def analyse(rows: list, min_impressions: int = 20, top: int = 10) -> dict:
    rows = [r for r in rows if r["impressions"] >= min_impressions]

    def is_homepage(url: str) -> bool:
        return urllib.parse.urlparse(url).path in ("", "/")

    low_ctr = sorted(
        (r for r in rows if r["position"] <= 20 and r["ctr"] < 0.02),
        key=lambda r: -r["impressions"],
    )[:top]
    striking = sorted(
        (r for r in rows if 8 <= r["position"] <= 20),
        key=lambda r: -r["impressions"],
    )[:top]
    # Best (lowest-position) page per query; if that is the homepage, no
    # dedicated page is really targeting the query.
    best = {}
    for r in rows:
        if r["query"] not in best or r["position"] < best[r["query"]]["position"]:
            best[r["query"]] = r
    no_page = sorted(
        (r for r in best.values() if is_homepage(r["page"])),
        key=lambda r: -r["impressions"],
    )[:top]
    return {"low_ctr": low_ctr, "striking_distance": striking, "no_dedicated_page": no_page}


def render_markdown(buckets: dict, meta: dict) -> str:
    lines = [f"# Search Console weekly pull — {meta['property']}",
             f"_{meta['start']} to {meta['end']} · {meta['row_count']} query/page rows · read-only_", ""]

    def section(title, rows, action):
        lines.append(f"## {title}")
        if not rows:
            lines.append("Nothing above the impressions threshold. \n")
            return
        lines.append(f"_{action}_")
        lines.append("")
        lines.append("| Query | Page | Impr. | Clicks | CTR | Pos. |")
        lines.append("|---|---|---:|---:|---:|---:|")
        for r in rows:
            page = urllib.parse.urlparse(r["page"]).path or "/"
            lines.append(f"| {r['query']} | {page} | {r['impressions']:.0f} | {r['clicks']:.0f} "
                         f"| {r['ctr'] * 100:.1f}% | {r['position']:.1f} |")
        lines.append("")

    section("Low CTR — title/meta fixes", buckets["low_ctr"],
            "Ranking on page 1-2 but under 2% CTR: rewrite title/meta to match the query's intent.")
    section("Striking distance (position 8-20) — expand", buckets["striking_distance"],
            "Close to page 1: expand the article, add internal links from stronger pages.")
    section("No dedicated page — next articles", buckets["no_dedicated_page"],
            "Only the homepage ranks for these: each is a new-article candidate.")
    return "\n".join(lines)


def property_from_config(config_path: str) -> str:
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    if cfg.get("gsc_property"):
        return cfg["gsc_property"]
    host = urllib.parse.urlparse(cfg["site_url"]).hostname or ""
    return f"sc-domain:{host.removeprefix('www.')}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--credentials", default=os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"),
                    help="Service-account JSON key (or set GOOGLE_APPLICATION_CREDENTIALS)")
    ap.add_argument("--property", help="sc-domain:example.com or https://example.com/ "
                                       "(default: gsc_property / site_url from .rankorca.json)")
    ap.add_argument("--config", default=".rankorca.json")
    ap.add_argument("--days", type=int, default=28, help="Lookback window (default 28)")
    ap.add_argument("--min-impressions", type=int, default=20)
    ap.add_argument("--top", type=int, default=10, help="Rows per bucket")
    ap.add_argument("--row-limit", type=int, default=5000)
    ap.add_argument("--input", help="Analyse saved rows JSON instead of calling the API")
    ap.add_argument("--save-rows", help="Also write the raw API rows to this path")
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = ap.parse_args()

    end = date.today() - timedelta(days=3)  # GSC final data lags ~2-3 days
    start = end - timedelta(days=args.days - 1)
    meta = {"start": start.isoformat(), "end": end.isoformat(), "property": args.property or "(offline input)"}

    if args.input:
        raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
        raw_rows = raw.get("rows", raw) if isinstance(raw, dict) else raw
    else:
        if not args.credentials:
            ap.error("no credentials: pass --credentials <key.json> or set "
                     "GOOGLE_APPLICATION_CREDENTIALS (setup: references/gsc-setup.md)")
        if not meta["property"] or meta["property"] == "(offline input)":
            if not Path(args.config).exists():
                ap.error(f"no --property and no {args.config} to derive one from")
            meta["property"] = property_from_config(args.config)
        creds = json.loads(Path(args.credentials).expanduser().read_text(encoding="utf-8"))
        if creds.get("type") != "service_account":
            ap.error("credentials file is not a service-account key (type != service_account)")
        token = service_account_token(creds)
        raw_rows = fetch_rows(token, meta["property"], meta["start"], meta["end"], args.row_limit)
        if args.save_rows:
            Path(args.save_rows).write_text(json.dumps({"rows": raw_rows}, indent=2), encoding="utf-8")

    rows = normalise(raw_rows)
    meta["row_count"] = len(rows)
    buckets = analyse(rows, args.min_impressions, args.top)
    if args.format == "json":
        print(json.dumps({"meta": meta, "buckets": buckets}, indent=2))
    else:
        print(render_markdown(buckets, meta))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, urllib.error.URLError) as e:
        print(f"error: {e}", file=sys.stderr)
        raise SystemExit(1)
