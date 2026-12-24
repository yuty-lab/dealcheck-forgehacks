#!/usr/bin/env python3
"""Generate the DealCheck demo video (captioned slides, no voiceover).

Requires Pillow + ffmpeg. Output: dealcheck-demo.mp4 next to this script.
Slide text mirrors demo-script.md; verdict cards quote real CLI output.
"""
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
W, H = 1280, 720
BG = (16, 20, 28)
FG = (235, 240, 245)
ACCENT = (64, 196, 255)
GREEN = (102, 217, 140)
ORANGE = (255, 171, 64)
RED = (255, 107, 107)
GREY = (160, 170, 180)


def font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
             "NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf"]
    for base in ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/noto/"]:
        for name in names:
            p = Path(base) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def slide(path, title, body, title_color=ACCENT, mono=False):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=title_color)
    d.text((70, 60), title, font=font(52, bold=True), fill=title_color)
    y = 170
    f = font(30)
    for para in body:
        if para == "":
            y += 22
            continue
        for line in textwrap.wrap(para, width=62):
            d.text((70, y), line, font=f, fill=FG)
            y += 44
        y += 14
    d.text((70, H - 60), "DealCheck · ForgeHacks December 2026 · AI + Cybersecurity",
           font=font(22), fill=GREY)
    img.save(path)


SLIDES = [
    ("DealCheck", ACCENT, 8, [
        "Is that \"free credits\" claim real?",
        "",
        "Verdicts backed by hands-on signup tests,",
        "not marketing pages.",
    ]),
    ("The problem", ACCENT, 14, [
        "Deal feeds promise: \"Free tier, no card!\"",
        "\"1,000 free credits!\"  \"$100 for developers!\"",
        "",
        "Reality after signup: forced payment methods,",
        "headline numbers that are really the price,",
        "eligibility gates in the fine print.",
    ]),
    ("How DealCheck works", ACCENT, 12, [
        "1. We actually register and test the claim.",
        "2. Evidence goes into an anonymized dataset.",
        "3. You paste a claim, you get a verdict card:",
        "",
        "TRUE FREE  ·  CARD WALL  ·  CLAIM MISLEADING",
        "UNVERIFIED (never presented as fact)",
    ]),
    ("CARD WALL — Fly.io", ORANGE, 16, [
        "Claim: \"Fly.io free tier, no card\"",
        "",
        "Verdict: CARD WALL (tested 2026-12-24)",
        "After registration the console forces a payment",
        "method before you can deploy. The \"$1k startup",
        "credits\" need a card plus business gates.",
        "No card, no usable free tier.",
    ]),
    ("TRUE FREE — Browserless", GREEN, 16, [
        "Claim: \"1,000 free units/month\"",
        "",
        "Verdict: TRUE FREE (tested 2026-12-20)",
        "$0/month, no payment method on file, overage",
        "pauses instead of charging. A real screenshot",
        "API call returned HTTP 200.",
    ]),
    ("CLAIM MISLEADING — Visually", RED, 16, [
        "Claim: \"1,000 free credits\"",
        "",
        "Verdict: CLAIM MISLEADING (tested 2026-12-24)",
        "1,000 credits is the COST of one film (~$10),",
        "not a gift. The real freebie: one watermarked",
        "film. The claim as posted does not exist.",
    ]),
    ("UNVERIFIED + red flags", GREY, 16, [
        "Claim: \"SuperAI $500 free credits, no card,",
        "lifetime free\"",
        "",
        "Verdict: UNVERIFIED — not tested yet.",
        "Red flags: \"no card\" bait phrasing, round-number",
        "grant, \"lifetime free\". Test before you trust.",
    ]),
    ("DealCheck", ACCENT, 10, [
        "Stop handing your card to bait claims.",
        "",
        "Python 3, standard library only. CLI + web UI.",
        "Dataset grows with every hands-on test batch.",
        "",
        "github.com/yuty-lab/dealcheck-forgehacks",
    ]),
]


def main():
    frames = []
    for i, (title, color, dur, body) in enumerate(SLIDES):
        p = HERE / f"slide-{i:02d}.png"
        slide(p, title, body, color)
        frames.append((p, dur))
    concat = HERE / "concat.txt"
    with open(concat, "w") as f:
        for p, dur in frames:
            f.write(f"file '{p.name}'\nduration {dur}\n")
        f.write(f"file '{frames[-1][0].name}'\n")
    out = HERE / "dealcheck-demo.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
         "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
         "-movflags", "+faststart", str(out)],
        check=True, cwd=HERE, capture_output=True, text=True)
    total = sum(d for _, d in frames)
    print(f"Wrote {out} ({total}s, {out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
