#!/usr/bin/env python3
"""DealCheck — verify "free credits" claims about AI/dev tools.

Paste a claim (tool name + what was promised). DealCheck matches it against
a dataset of claims that were verified by actually signing up and testing,
and returns a verdict card:

  TRUE_FREE         the free tier/credits are real, no card needed
  CARD_WALL         signup works, but a payment method is forced before use
  CLAIM_MISLEADING  the claim as posted does not exist / is bait
  UNVERIFIED        not in the tested dataset yet (heuristic red flags only)

Usage:
  python3 dealcheck.py check "Fly.io free tier no card"
  python3 dealcheck.py list
  python3 dealcheck.py serve [--port 8000]   # local web UI

Standard library only. No network calls, no accounts, no tracking.
"""
import argparse
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

DATA_PATH = Path(__file__).parent / "data" / "claims.json"

VERDICTS = {
    "TRUE_FREE": ("✅ TRUE FREE", "Verified by hands-on signup: usable without a payment method."),
    "CARD_WALL": ("🧱 CARD WALL", "A payment method is forced before the 'free' offer can be used."),
    "CLAIM_MISLEADING": ("🚩 CLAIM MISLEADING", "The claim as posted does not match reality."),
    "UNVERIFIED": ("❓ UNVERIFIED", "Not in the tested dataset. Treat as unproven until someone signs up and checks."),
}

# Heuristic red flags for claims we have not tested yet. These never override
# a tested record; they only annotate UNVERIFIED results.
RED_FLAGS = [
    (r"\b(no card|no credit card|without a card)\b.*\b(free|credits?)\b",
     "'No card' + free credits is the single most common bait phrasing in deal posts."),
    (r"\$\s?(100|200|500|1000|1,000|10,?000)\b.*\b(free|credits?|grant)\b",
     "Large round-number credit grants usually hide card, business-eligibility, or expiry gates."),
    (r"\b(lifetime|forever free|free forever)\b",
     "'Lifetime free' offers are frequently re-priced or revoked; check the pricing page fine print."),
    (r"\b(startup|yc|accelerator)\b.*\b(credits?|grant)\b",
     "Startup credit programs typically require a card on file and company verification."),
    (r"\b(1,?000|10,?000|100,?000)\s*(free\s*)?(credits?|tokens?)\b",
     "Big credit numbers are often the per-action cost, not a gift (see the Visually case)."),
]


def load_claims():
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)["claims"]


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def find_record(query, claims):
    """Match a free-text claim to a tested record by tool name/alias."""
    q = " " + normalize(query) + " "
    best, best_len = None, 0
    for rec in claims:
        for name in [rec["tool"]] + rec.get("aliases", []):
            n = normalize(name)
            if n and (" " + n + " " in q or n.replace(" ", "") in q.replace(" ", "")):
                if len(n) > best_len:
                    best, best_len = rec, len(n)
    return best


def red_flags(query):
    text = query.lower()
    return [msg for pat, msg in RED_FLAGS if re.search(pat, text)]


def check(query, claims=None):
    claims = claims if claims is not None else load_claims()
    rec = find_record(query, claims)
    if rec:
        label, blurb = VERDICTS[rec["verdict"]]
        return {
            "query": query,
            "verdict": rec["verdict"],
            "label": label,
            "blurb": blurb,
            "tool": rec["tool"],
            "claim_tested": rec["claim"],
            "evidence": rec["evidence"],
            "tested_on": rec["tested_on"],
            "card_required": rec["card_required"],
            "red_flags": [],
        }
    label, blurb = VERDICTS["UNVERIFIED"]
    return {
        "query": query,
        "verdict": "UNVERIFIED",
        "label": label,
        "blurb": blurb,
        "tool": None,
        "claim_tested": None,
        "evidence": "No hands-on test on record. Before trusting this claim: "
                    "register with a throwaway account, open the billing page, "
                    "and check whether a payment method is demanded before first use.",
        "tested_on": None,
        "card_required": None,
        "red_flags": red_flags(query),
    }


def render_card(result):
    lines = [f"DealCheck verdict for: {result['query']!r}",
             f"{result['label']} — {result['blurb']}"]
    if result["tool"]:
        lines.append(f"Tool: {result['tool']}  |  Claim tested: {result['claim_tested']}")
        lines.append(f"Card required: {'yes' if result['card_required'] else 'no'}"
                     f"  |  Tested: {result['tested_on']}")
    lines.append(f"Evidence: {result['evidence']}")
    for flag in result["red_flags"]:
        lines.append(f"Red flag: {flag}")
    return "\n".join(lines)


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>DealCheck — is that 'free credits' claim real?</title>
<style>body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px}
input{width:75%;padding:10px;font-size:16px}button{padding:10px 16px;font-size:16px}
.card{border:1px solid #ccc;border-radius:12px;padding:16px;margin-top:20px}
.TRUE_FREE{border-color:#2e7d32}.CARD_WALL{border-color:#e65100}
.CLAIM_MISLEADING{border-color:#c62828}.UNVERIFIED{border-color:#888}
small{color:#555}</style></head><body>
<h1>DealCheck</h1>
<p>Paste an AI/dev-tool "free credits" claim. Verdicts come from real signup
tests, not marketing pages.</p>
<form method="get"><input name="q" placeholder="e.g. Fly.io free tier no card" value="{q}">
<button>Check</button></form>
{card}
<p><small>Dataset: December 2026 hands-on tests. Unverified claims are never
presented as fact.</small></p></body></html>"""


def make_handler(claims):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urlparse(self.path)
            q = parse_qs(parsed.query).get("q", [""])[0]
            card = ""
            if q:
                r = check(q, claims)
                flags = "".join(f"<p>🚩 {f}</p>" for f in r["red_flags"])
                meta = (f"<p><small>Claim tested: {r['claim_tested']} · "
                        f"Card required: {'yes' if r['card_required'] else 'no'} · "
                        f"Tested {r['tested_on']}</small></p>") if r["tool"] else ""
                card = (f'<div class="card {r["verdict"]}"><h2>{r["label"]}</h2>'
                        f"<p>{r['blurb']}</p>{meta}<p>{r['evidence']}</p>{flags}</div>")
            body = PAGE.replace("{q}", q.replace('"', "&quot;")).replace("{card}", card).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return Handler


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_check = sub.add_parser("check", help="check one claim")
    p_check.add_argument("claim", nargs="+")
    p_check.add_argument("--json", action="store_true")
    sub.add_parser("list", help="list all tested claims")
    p_serve = sub.add_parser("serve", help="run the local web UI")
    p_serve.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    claims = load_claims()
    if args.cmd == "check":
        result = check(" ".join(args.claim), claims)
        print(json.dumps(result, indent=2) if args.json else render_card(result))
    elif args.cmd == "list":
        for rec in claims:
            print(f"{VERDICTS[rec['verdict']][0]:22} {rec['tool']:14} {rec['claim']} (tested {rec['tested_on']})")
    elif args.cmd == "serve":
        server = HTTPServer(("127.0.0.1", args.port), make_handler(claims))
        print(f"DealCheck UI at http://127.0.0.1:{args.port}/  (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
