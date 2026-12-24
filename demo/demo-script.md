# DealCheck demo script (≤3 min, captioned, no voiceover)

Generated video: `dealcheck-demo.mp4` (118s) via `make_demo.py` (Pillow slides + FFmpeg).
Verdict cards quote real CLI output from the shipped code and dataset.

| Time | Slide | Caption / narration text |
|---|---|---|
| 0:00–0:08 | Title | DealCheck — Is that "free credits" claim real? Verdicts backed by hands-on signup tests, not marketing pages. |
| 0:08–0:22 | The problem | Deal feeds promise "Free tier, no card!", "1,000 free credits!", "$100 for developers!". Reality after signup: forced payment methods, headline numbers that are really the price, eligibility gates in the fine print. |
| 0:22–0:34 | How it works | 1) We actually register and test the claim. 2) Evidence goes into an anonymized dataset. 3) You paste a claim, you get a verdict card: TRUE FREE · CARD WALL · CLAIM MISLEADING · UNVERIFIED (never presented as fact). |
| 0:34–0:50 | CARD WALL — Fly.io | Claim: "Fly.io free tier, no card". Verdict: CARD WALL (tested 2026-12-24). The console forces a payment method before deploy; "$1k startup credits" need a card plus business gates. |
| 0:50–1:06 | TRUE FREE — Browserless | Claim: "1,000 free units/month". Verdict: TRUE FREE (tested 2026-12-20). $0/month, no card on file, overage pauses; real screenshot API call returned HTTP 200. |
| 1:06–1:22 | CLAIM MISLEADING — Visually | Claim: "1,000 free credits". Verdict: CLAIM MISLEADING (tested 2026-12-24). 1,000 credits is the cost of one film (~$10), not a gift; real freebie is one watermarked film. |
| 1:22–1:38 | UNVERIFIED + red flags | Claim: "SuperAI $500 free credits, no card, lifetime free". Verdict: UNVERIFIED. Red flags: "no card" bait, round-number grant, "lifetime free". Test before you trust. |
| 1:38–1:58 | Closing | Stop handing your card to bait claims. Python 3, standard library only, CLI + web UI. github.com/yuty-lab/dealcheck-forgehacks |
