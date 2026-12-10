#!/usr/bin/env python3
"""Draw the README diagrams (beige + deep green) into docs/assets/.

usage: python scripts/make_readme_diagrams.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets"
S = 2  # draw at 2x for sharp rendering

BG, CARD, LINE = "#F4EEE1", "#FBF8F1", "#D8CDB7"
GREEN, GREEN_2, GREEN_SOFT = "#1F4D3A", "#2F6B4F", "#E3EBDD"
INK, MUTED, AMBER = "#2B2620", "#6B6152", "#9A6B1F"
SUP = "/System/Library/Fonts/Supplemental/"


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(SUP + name, size * S)


SERIF_B, SERIF = "Times New Roman Bold.ttf", "Times New Roman.ttf"
SANS, SANS_B = "Arial.ttf", "Arial Bold.ttf"


class Canvas:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w * S, h * S), BG)
        self.d = ImageDraw.Draw(self.im)

    def box(self, x, y, w, h, fill=CARD, outline=LINE, width=2, r=14):
        self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=r * S, fill=fill,
                                 outline=outline, width=width * S)

    def text(self, x, y, s, f, fill=INK, anchor="la", spacing=6):
        if "\n" in s:
            self.d.multiline_text((x * S, y * S), s, font=f, fill=fill, spacing=spacing * S, anchor=anchor)
        else:
            self.d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)

    def arrow(self, x1, y1, x2, y2, color=GREEN_2, width=3):
        d = self.d
        d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=color, width=width * S)
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        L, Wd = 13, 7
        p = [(x2, y2), (x2 - L * math.cos(a) + Wd * math.sin(a), y2 - L * math.sin(a) - Wd * math.cos(a)),
             (x2 - L * math.cos(a) - Wd * math.sin(a), y2 - L * math.sin(a) + Wd * math.cos(a))]
        d.polygon([(px * S, py * S) for px, py in p], fill=color)

    def card(self, x, y, w, h, kicker, title, body, head=GREEN, fill=CARD):
        self.box(x, y, w, h, fill=fill)
        self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + 8) * S], radius=4 * S, fill=head)
        self.text(x + 20, y + 26, kicker, font(SANS_B, 13), fill=head)
        self.text(x + 20, y + 50, title, font(SERIF_B, 22), fill=INK)
        self.text(x + 20, y + 92, body, font(SANS, 15), fill=MUTED, spacing=7)

    def save(self, name):
        self.im.save(OUT / name, optimize=True)


def architecture():
    c = Canvas(1600, 860)
    c.text(60, 50, "HOW STATUTE AUDITS AN INVOICE", font(SANS_B, 15), fill=GREEN_2)
    c.text(60, 78, "The model reads. The rules decide.", font(SERIF_B, 38))
    c.text(60, 132, "Everything runs on one laptop. No invoice leaves the machine.", font(SANS, 18), fill=MUTED)

    y, h, w, gap = 210, 300, 330, 60
    xs = [60 + i * (w + gap) for i in range(4)]
    c.card(xs[0], y, w, h, "INPUT", "Invoice text",
           "From any ERP, PDF export\nor scan text: Tally, Zoho,\nSAP, marketplace bills,\nHindi-English layouts.\n\nNoisy spacing, wrapped\nlines and OCR slips are\nexpected.")
    c.card(xs[1], y, w, h, "1  READ  (NEURAL)", "Fine-tuned 4B reader",
           "Qwen3.5-4B + LoRA, trained\nwith Adaption AutoScientist.\nServed by Ollama as a\n2.7 GB GGUF, fully offline.\n\nOutput: typed JSON facts\n(parties, lines, rates, totals).", head=GREEN_2)
    c.card(xs[2], y, w, h, "2  DECIDE  (DETERMINISTIC)", "GST rules engine",
           "Rule 46 particulars\nPlace of supply (IGST s.7/8/10)\nTime of supply (CGST s.12/14)\nReverse charge (s.9)\nGSTIN Mod-36 checksum\nCBIC rate tables by date")
    c.card(xs[3], y, w, h, "OUTPUT", "Verdict + citations",
           "PASS_CHECKED_SUBSET\nISSUES_FOUND\nNEEDS_REVIEW\nOUT_OF_SCOPE\n\nEvery finding cites the\nrule it comes from.")
    for i in range(3):
        c.arrow(xs[i] + w + 6, y + h / 2, xs[i + 1] - 8, y + h / 2)
    # schema gate between reader and engine
    gx = xs[1] + w + gap / 2
    c.box(gx - 62, y + h + 26, 124, 60, fill=GREEN_SOFT, outline=GREEN_2)
    c.text(gx, y + h + 42, "schema check", font(SANS_B, 14), fill=GREEN, anchor="ma")
    c.text(gx, y + h + 62, "+ repair", font(SANS, 14), fill=GREEN, anchor="ma")
    c.d.line([gx * S, (y + h / 2 + 12) * S, gx * S, (y + h + 26) * S], fill=LINE, width=2 * S)

    # app band
    by = 640
    c.box(60, by, 1480, 150, fill=GREEN, outline=GREEN, r=16)
    c.text(90, by + 28, "LOCAL WEB APP  ·  127.0.0.1:8765", font(SANS_B, 14), fill="#CFE0D3")
    c.text(90, by + 56, "What an auditor sees", font(SERIF_B, 26), fill="#FBF8F1")
    items = ["Regex vs model,\nside by side", "Rupee exposure: ITC,\nshortfall, 18% interest", "One-click Form\nGST DRC-01A draft",
             "Unknown cases\nabstain, never guess"]
    for i, t in enumerate(items):
        x = 470 + i * 270
        c.text(x, by + 48, t, font(SANS, 17), fill="#FBF8F1", spacing=8)
    c.d.line([(xs[3] + w / 2) * S, (y + h) * S, (xs[3] + w / 2) * S, by * S], fill=GREEN_2, width=3 * S)
    c.save("architecture.png")


def process():
    c = Canvas(1600, 980)
    c.text(60, 50, "HOW STATUTE WAS BUILT AND MEASURED", font(SANS_B, 15), fill=GREEN_2)
    c.text(60, 78, "From synthetic invoices to an honest benchmark", font(SERIF_B, 38))
    c.text(60, 132, "Two independent programs make and check every label. Test sets never leave the laptop.",
           font(SANS, 18), fill=MUTED)

    w, h = 330, 190
    row1 = 210
    xs = [60 + i * (w + 53.3) for i in range(4)]
    steps = [
        ("1  GENERATE", "Generator A", "Synthetic GST invoices with\nknown, injected defects:\nwrong rate, wrong tax head,\nbad GSTIN, maths errors."),
        ("2  VERIFY", "Verifier B", "Independent code re-derives\nevery label from clean facts.\nAgreement with Generator A:\n1.0 on all splits."),
        ("3  SPLIT", "Train / dev / test", "train 3,939 SFT rows (public)\ndev 600 (frozen)\nhidden_v2 600  (local only)\nood_layouts 100  (local only)"),
        ("4  ADAPT", "Adaption platform", "AutoScientist LoRA runs on\n5 models, 4B to 70B.\nInvent, Augment, Localize\nto widen training data."),
    ]
    for i, (k, t, b) in enumerate(steps):
        c.card(xs[i], row1, w, h, k, t, b, head=GREEN if i % 2 == 0 else GREEN_2)
        if i < 3:
            c.arrow(xs[i] + w + 6, row1 + h / 2, xs[i + 1] - 8, row1 + h / 2)

    row2 = 500
    steps2 = [
        ("5  EXPORT", "Merge + quantise", "4B adapter merged and\nquantised on Kaggle to a\n2.7 GB GGUF for Ollama."),
        ("6  BASELINE", "A0: regex rules", "Hand-written parser on the\nsame invoices, same engine.\nThe bar to beat."),
        ("7  EVALUATE", "A4 vs A0", "Exact invoice label, verdict,\nfield accuracy, missed issues.\nPaired bootstrap 95% CIs."),
        ("8  REPORT", "Everything, incl. losses", "Weak spots and failed ideas\nare published, not hidden.\nRaw test outputs stay local."),
    ]
    xs2 = list(reversed(xs))
    for i, (k, t, b) in enumerate(steps2):
        c.card(xs2[i], row2, w, h, k, t, b, head=GREEN_2 if i % 2 == 0 else GREEN)
        if i < 3:
            c.arrow(xs2[i] - 6, row2 + h / 2, xs2[i + 1] + w + 8, row2 + h / 2)
    # turn from step 4 down to step 5
    tx = xs[3] + w / 2
    c.arrow(tx, row1 + h + 6, tx, row2 - 8)

    # results strip
    ry = 770
    c.box(60, ry, 1480, 150, fill=GREEN_SOFT, outline=GREEN_2, r=16)
    c.text(90, ry + 26, "RESULTS  (fine-tuned A4 vs regex A0, exact invoice label)", font(SANS_B, 14), fill=GREEN)
    res = [("85.7%  vs  22.3%", "600 fresh unseen invoices\n+63.3 pp, 95% CI 59–68"),
           ("41%  vs  5%", "100 invoices, 8 layouts\nnever seen in training"),
           ("91.7%  vs  78.3%", "frozen dev set\n(n = 120)"),
           ("0", "real issues missed\non any test set")]
    for i, (big, small) in enumerate(res):
        x = 90 + i * 365
        c.text(x, ry + 56, big, font(SERIF_B, 28), fill=GREEN)
        c.text(x, ry + 96, small, font(SANS, 15), fill=MUTED, spacing=5)
    c.save("process.png")


if __name__ == "__main__":
    architecture()
    process()
    print("wrote docs/assets/architecture.png and docs/assets/process.png")
