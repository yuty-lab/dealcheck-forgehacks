# DealCheck — is that "free credits" claim real?

ForgeHacks December 2026 submission · Track: AI + Cybersecurity (scam / deceptive-offer detection)

## The problem

Every day, deal feeds and social posts promise things like *"Fly.io free tier, no card!"*,
*"1,000 free credits!"*, *"$100 free credits for developers!"*. A large share of these claims
collapse the moment you actually sign up:

- the console forces a **payment method** before you can use anything ("card wall"),
- the headline number is the **per-action cost**, not a gift,
- or the credit exists only behind business-eligibility and expiry gates buried in fine print.

People waste time, hand over cards, and sometimes get charged. There is no quick way to check
a claim against reality, because marketing pages never tell you about the card wall.

## The solution

DealCheck is a verdict engine backed by **hands-on signup tests**. Each claim in the dataset
was verified by actually registering an account, opening the console/billing page, and where
possible running a real API call. Paste a claim and you get a verdict card:

| Verdict | Meaning |
|---|---|
| ✅ **TRUE FREE** | Verified usable without a payment method |
| 🧱 **CARD WALL** | A payment method is forced before the "free" offer can be used |
| 🚩 **CLAIM MISLEADING** | The claim as posted does not match reality |
| ❓ **UNVERIFIED** | Not tested yet — never presented as fact; heuristic red flags only |

Example findings from the December 2026 test batch:

- **Browserless** — ✅ true free: 1,000 units/month, $0, no card; a real screenshot API call returned 200.
- **Fly.io / Render** — 🧱 card wall: registration works, actual use demands a payment method.
- **Visually "1,000 free credits"** — 🚩 misleading: 1,000 credits is the *cost* of one film (~$10); the real freebie is one watermarked film.
- **Isaacus "$100 free credits"** — 🧱 card first, ~2-month spend window in the fine print.

## Run it

Python 3, standard library only — no installs, no network, no accounts.

```bash
# Check a claim
python3 dealcheck.py check "Fly.io free tier no card"
python3 dealcheck.py check "Browserless 1000 free units" --json

# List every tested claim
python3 dealcheck.py list

# Local web UI
python3 dealcheck.py serve            # http://127.0.0.1:8000/

# Tests
python3 -m unittest discover -s tests -v
```

## How it works

1. **Dataset** (`data/claims.json`) — anonymized records from real December 2026 signup tests:
   tool, claim as circulated, verdict, evidence summary, test date, card-required flag.
   No account identifiers, emails, or credentials are stored.
2. **Matcher** (`dealcheck.py`) — normalizes the pasted claim and matches tool names/aliases
   against the dataset, longest match wins.
3. **Red-flag heuristics** — for claims not yet tested, DealCheck returns `UNVERIFIED` plus
   pattern-based warnings learned from the tested bait (e.g. "'no card' + free credits",
   round-number grants, "lifetime free", credit numbers that are really per-action costs).
   Heuristics never override a tested record.

## Demo

`demo/` contains a ≤3-minute captioned demo video (`dealcheck-demo.mp4`) and the
second-by-second script (`demo-script.md`) used to produce it. The demo walks through:
the pain point → checking a card-wall claim → checking a true-free claim → the misleading
"1,000 credits" case → an unverified claim with red flags.

## What's next

- Grow the dataset with a weekly hands-on test batch and expiry dates on every record.
- Browser extension that flags claim posts inline.
- Community submissions with a strict rule: a verdict only enters the dataset after a
  reproduced signup test with evidence.

## Built with

Python 3 (standard library), JSON dataset, HTML/CSS. Demo video generated locally with
Pillow + FFmpeg.
