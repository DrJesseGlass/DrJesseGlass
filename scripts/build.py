#!/usr/bin/env python3
"""Build the profile README's graphics: assets/header.svg, stats.svg, work.svg
and the link buttons (assets/button-*.svg).

    python3 scripts/build.py             # rebuild from data.json
    python3 scripts/build.py --refresh   # first update data.json from GitHub and
                                         # the Candle review-order report
    python3 scripts/build.py --logos PNG # remake the two logo files (needs Pillow)

Each graphic is one SVG in GitHub's own colors (Primer) that follows the
viewer's light or dark theme and holds still under prefers-reduced-motion.
The Lean theorem counts come from private repositories, so --refresh leaves
them alone; update them in data.json by hand.

The logos are jesse.glass's site/public/logo-glass.png at 224px, as WebP. The
light one has the site's light-theme filter baked in (invert, then rotate the
hue 180 degrees), which turns white glass into smoked glass.
"""
import base64
import html
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data.json"
REPORT = "https://schnelling-point.github.io/contribution-impact-ranking/huggingface-candle/"

SANS = '-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif'
MONO = 'ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace'

# GitHub's Primer colors, (light, dark), except the accent: an earth-tone
# olive in place of GitHub blue, 5.4:1 or better on every background here.
TEXT = {
    "fg": ("#1f2328", "#f0f6fc"),
    "mu": ("#59636e", "#9198a1"),
    "ac": ("#626b2a", "#b4b874"),
    "ok": ("#1a7f37", "#3fb950"),
    "wa": ("#9a6700", "#d29922"),
    "bad": ("#cf222e", "#f85149"),
    "pu": ("#8250df", "#ab7df8"),
}
LINE = ("#d1d9e0", "#3d444d")
CARD = ("#f6f8fa", "#151b23")
CANVAS = ("#ffffff", "#0d1117")

SUBLINE = "AI systems engineer (PhD) · founder of Glass Digital LLC"

# The tagline edits itself: "Opaque System Design", then "Opaque" is deleted a letter
# at a time and "Transparent" typed in its place. Each intermediate string is
# its own <text>, laid out by the browser, so " System Design" moves over exactly as
# it would in an editor, whatever font the viewer has.
OLD, NEW, REST = "Opaque", "Transparent", " System Design"
EDIT_AT = 2.2       # s: "Opaque System Design" waits, cursor blinking, until here
DELETE_STEP = 0.22  # s per deleted letter
EMPTY_PAUSE = 0.6   # s with the word gone, before typing starts
TYPE_STEP = 0.16    # s per typed letter
HOLD = 6.5          # s the finished line stays before the edit replays. It loops so
                    # that a viewer who looks late, or whose browser reuses an image
                    # that already finished, still sees it.
TAG_SIZE = 26
# The cursor is a "|": about 0.26em wide with its stroke 0.09em in. It is pulled
# back to sit against the last letter, then its width is taken back so the rest
# stays where the text alone would put it.
# While letters are being deleted or typed, the cursor gets a few px of its
# own so the space after it still reads as a space. A line at rest (cursor
# blinking) gets none, so the gap doesn't widen while the cursor is off; each
# switch lands with a letter appearing or going, so nothing visibly jumps.
CARET_ADVANCE, CARET_BEARING = 0.26, 0.09  # em
CURSOR_ROOM = 3  # px


def palette() -> str:
    def rules(i: int) -> str:
        out = [f".{k}{{fill:{v[i]}}}.k-{k}{{fill:{v[i]};stroke:{v[i]}}}.sk-{k}{{stroke:{v[i]}}}"
               for k, v in TEXT.items()]
        out.append(f".s-line{{stroke:{LINE[i]}}}")
        out.append(f".card{{fill:{CARD[i]};stroke:{LINE[i]}}}")
        out.append(f".term{{fill:{CANVAS[i]};stroke:{LINE[i]}}}")
        return "".join(out)
    return f"{rules(0)}\n@media (prefers-color-scheme:dark){{{rules(1)}}}"


def t(s: str) -> str:
    return html.escape(s, quote=False)


def svg(w: int, h: int, label: str, style: str, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">\n'
            f"<style>\ntext{{font-family:{SANS}}}\n{palette()}\n{style}\n</style>\n"
            f"{body}\n</svg>\n")


def pct(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".") + "%"


# --- header ------------------------------------------------------------------

def header(d: dict) -> str:
    def logo(theme: str) -> str:
        b64 = base64.b64encode((ROOT / f"assets/logo-{theme}.webp").read_bytes()).decode()
        return (f'<image class="logo-{theme}" href="data:image/webp;base64,{b64}" '
                f'x="20" y="26" width="148" height="148"/>')

    # One loop of the edit: (prefix, shown from, shown until, cursor blinks until or
    # None for a solid cursor while letters are going or coming).
    states, at = [(OLD, 0.4, EDIT_AT, EDIT_AT)], EDIT_AT
    for n in range(len(OLD) - 1, 0, -1):
        states.append((OLD[:n], at, at + DELETE_STEP, None))
        at += DELETE_STEP
    states.append(("", at, at + EMPTY_PAUSE, at + EMPTY_PAUSE))
    at += EMPTY_PAUSE
    for n in range(1, len(NEW)):
        states.append((NEW[:n], at, at + TYPE_STEP, None))
        at += TYPE_STEP
    states.append((NEW, at, at + HOLD, at + 4))  # four blinks, then the line rests
    total = at + HOLD + 0.8  # fade out, then a beat of blank before the loop starts over
    # Every line and every cursor runs on this one clock, so each hands off to
    # the next on the same frame, loop after loop.

    def p(sec: float) -> str:
        return pct(sec / total * 100)

    css, texts = [], []
    last = len(states) - 1
    for i, (prefix, start, end, blink_until) in enumerate(states):
        if i == 0:  # fades in
            show = (f"0%,{p(start)}{{opacity:0;animation-timing-function:ease-out}}"
                    f"{p(start + 0.4)}{{opacity:1;animation-timing-function:step-end}}")
        else:
            show = f"0%{{opacity:0}}{p(start)}{{opacity:1}}"
        if i == last:  # fades out
            hide = f"{p(end)}{{opacity:1;animation-timing-function:ease-in}}{p(end + 0.4)},100%{{opacity:0}}"
        else:
            hide = f"{p(end)},100%{{opacity:0}}"
        css.append(f"@keyframes e{i}{{{show}{hide}}}")
        cursor = 'class="caret"'
        if blink_until is not None:  # a cursor at rest blinks, half a second on, half off
            frames, sec, on = [], start, True
            while sec < blink_until - 1e-6:
                frames.append(f"{p(sec)}{{fill-opacity:{int(on)}}}")
                sec, on = sec + 0.5, not on
            css.append(f"@keyframes c{i}{{0%{{fill-opacity:1}}{''.join(frames)}{p(blink_until)},100%{{fill-opacity:0}}}}")
            cursor = f'class="caret blink" style="animation-name:c{i}"'
        to_letter = 0.5 - CARET_BEARING * TAG_SIZE
        cursor_back = -(to_letter + CARET_ADVANCE * TAG_SIZE) + (0 if blink_until else CURSOR_ROOM)
        texts.append(
            f'<text class="ac st{" st-final" if i == last else ""}" style="animation-name:e{i}" '
            f'x="196" y="136" font-size="{TAG_SIZE}" font-weight="600">{t(prefix)}'
            f'<tspan {cursor} font-weight="300" dx="{to_letter:.1f}">|</tspan>'
            f'<tspan dx="{cursor_back:.1f}">{t(REST)}</tspan></text>')

    css = "\n".join(css)
    style = f"""
.logo-dark{{display:none}}
@media (prefers-color-scheme:dark){{.logo-light{{display:none}}.logo-dark{{display:inline}}}}
.up{{opacity:0;animation:up .8s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
.logo{{opacity:0;transform-box:fill-box;transform-origin:50% 50%;animation:logo 1.2s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes logo{{from{{opacity:0;transform:scale(.8) rotate(-12deg)}}to{{opacity:1;transform:scale(1) rotate(0)}}}}
.st,.blink{{animation-duration:{total:.2f}s;animation-timing-function:step-end;animation-iteration-count:infinite}}
.st{{opacity:0}}
{css}
@media (prefers-reduced-motion:reduce){{.up,.logo{{animation:none;opacity:1}}
.st{{animation:none!important}}.st-final{{opacity:1}}.caret{{animation:none!important;fill-opacity:0}}}}"""
    body = f"""<g class="logo">{logo("light")}{logo("dark")}</g>
<text class="fg up" x="194" y="90" font-size="50" font-weight="700" letter-spacing="-0.5" style="animation-delay:.15s">Jesse Glass</text>
{chr(10).join(texts)}
<text class="mu up" x="196" y="172" font-size="16" style="animation-delay:.45s">{t(SUBLINE)}</text>"""
    label = f"Jesse Glass. {OLD}{REST}, edited to read {NEW}{REST}. {SUBLINE}."
    return svg(900, 200, label, style, body)


# --- stats -------------------------------------------------------------------

def stats(d: dict) -> str:
    cards = [
        (str(d["merged_upstream"]), "PRs merged upstream", f'{d["merged_candle"]} in Hugging Face Candle', "ac"),
        ("2–5×", "faster GPU decoding", "Candle KV cache, merged", "ok"),
        (str(d["review"]["prs"]), "open PRs, ranked daily", "Candle review order", "wa"),
        (str(sum(d["lean"].values())), "theorems in Lean", "none rests on sorry", "pu"),
    ]
    w, gap = 208, 20
    x0 = (900 - (4 * w + 3 * gap)) // 2
    body = []
    for i, (num, label, sub, color) in enumerate(cards):
        x = x0 + i * (w + gap)
        body.append(
            f'<g class="cd" style="animation-delay:{0.1 + 0.12 * i:.2f}s">'
            f'<rect class="card" x="{x}" y="4" width="{w}" height="124" rx="12"/>'
            f'<rect class="{color} bar" style="animation-delay:{0.45 + 0.12 * i:.2f}s" x="{x + 16}" y="22" width="4" height="88" rx="2"/>'
            f'<text class="fg" x="{x + 32}" y="64" font-size="38" font-weight="700" letter-spacing="-0.5">{t(num)}</text>'
            f'<text class="fg" x="{x + 32}" y="90" font-size="14" font-weight="600">{t(label)}</text>'
            f'<text class="mu" x="{x + 32}" y="110" font-size="13">{t(sub)}</text></g>')
    style = """
.cd{opacity:0;animation:up .7s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}
.bar{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(0);animation:grow .9s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes grow{to{transform:scaleY(1)}}
@media (prefers-reduced-motion:reduce){.cd,.bar{animation:none;opacity:1;transform:none}}"""
    label = "; ".join(f"{n} {l} ({s})" for n, l, s, _ in cards)
    return svg(900, 132, label, style, "\n".join(body))


# --- work: three panels that loop --------------------------------------------

PANEL_W, PANEL_H = 282, 296
PANELS_X = (1, 309, 617)
CYCLE = 10.0  # seconds; every panel loops on the same beat

# Drug development: compounds set off one after another, and each stays where
# it stopped, so every loop ends on the attrition staircase: about 1 in 10
# compounds entering phase 1 is approved.
STAGES = (("Phase 1", 54), ("Phase 2", 120), ("Phase 3", 186), ("Approved", 252))
DOT_START, DOT_SPEED = 16, 72  # px, px/s
DOT_STOPS = (1, 2, 1, 3, 1, 2, 4, 1, 2, 3)  # the stage (1-based) where each compound stops
DOT_GAP = 0.45  # s between departures

# Open-source review: pull requests drop into the report's three lanes.
LANES = (("Fast", "fast", "ok", 52), ("Standard", "standard", "wa", 141), ("Careful", "careful", "bad", 230))
CHIP_LANES = (1, 0, 1, 1, 2, 0, 1, 0, 1)  # index into LANES, in arrival order
CHIP_START = (141, 78)

LEAN_NAMES = {"trial-enrollment-model": "enrollment model",
              "gaussian-classification": "gaussian classification",
              "ssvm-duality": "ssvm duality"}


def panel_title(title: str, sub: str) -> str:
    return (f'<text class="fg" x="18" y="34" font-size="16" font-weight="600">{t(title)}</text>'
            f'<text class="mu" x="18" y="54" font-size="13">{t(sub)}</text>')


def trials_panel() -> tuple[str, str]:
    css = [".dot{animation-duration:%ss;animation-iteration-count:infinite;animation-timing-function:linear;"
           "animation-fill-mode:both}" % CYCLE,
           ".ring{transform-box:fill-box;transform-origin:50% 50%}"]
    body = [panel_title("Drug development", "About 1 in 10 reaches approval")]
    for name, x in STAGES:
        approved = name == "Approved"
        body.append(f'<line class="s-line" x1="{x}" y1="78" x2="{x}" y2="246" stroke-width="1.5" stroke-dasharray="2 4"/>')
        body.append(f'<text class="{"ok" if approved else "mu"}" x="{x}" y="270" font-size="12" '
                    f'font-weight="{600 if approved else 400}" text-anchor="middle">{name}</text>')
    for i, stop in enumerate(DOT_STOPS):
        y = 88 + i * 16
        dx = STAGES[stop - 1][1] - DOT_START
        go = (0.3 + i * DOT_GAP) / CYCLE * 100
        at = go + dx / DOT_SPEED / CYCLE * 100
        approved = stop == len(STAGES)
        # The moving dot, then what it becomes: grey where it stopped, or green.
        css.append(f"@keyframes a{i}{{0%,{pct(go)}{{opacity:0;transform:translate(0,0)}}"
                   f"{pct(go + 1.5)}{{opacity:1;transform:translate({DOT_SPEED * CYCLE * 0.015:.1f}px,0)}}"
                   f"{pct(at)},92%{{opacity:1;transform:translate({dx}px,0)}}"
                   f"97%,100%{{opacity:0;transform:translate({dx}px,0)}}}}")
        css.append(f"@keyframes a{i}m{{0%,{pct(at)}{{opacity:1}}{pct(at + 1.5)},100%{{opacity:0}}}}")
        css.append(f"@keyframes a{i}e{{0%,{pct(at)}{{opacity:0}}{pct(at + 1.5)},100%{{opacity:1}}}}")
        end = (f'<circle class="ok dot" style="animation-name:a{i}e" cx="{DOT_START}" cy="{y}" r="5.5"/>'
               f'<circle class="ring sk-ok dot" style="animation-name:a{i}r" cx="{DOT_START}" cy="{y}" r="5.5" fill="none" stroke-width="1.5"/>'
               if approved else
               f'<circle class="mu dot" style="animation-name:a{i}e" cx="{DOT_START}" cy="{y}" r="4.5" fill-opacity=".45"/>')
        if approved:
            css.append(f"@keyframes a{i}r{{0%,{pct(at)}{{opacity:0;transform:scale(1)}}"
                       f"{pct(at + 1)}{{opacity:.9;transform:scale(1)}}{pct(at + 14)},100%{{opacity:0;transform:scale(3.4)}}}}")
        body.append(f'<g class="dot" style="animation-name:a{i}">'
                    f'<circle class="ac dot" style="animation-name:a{i}m" cx="{DOT_START}" cy="{y}" r="5"/>{end}</g>')
    return "\n".join(css), "".join(body)


def review_panel(review: dict) -> tuple[str, str]:
    css = [".chip{animation-duration:%ss;animation-iteration-count:infinite;animation-fill-mode:both;"
           "animation-timing-function:cubic-bezier(.3,.7,.3,1)}" % CYCLE]
    body = [panel_title("Open-source review", f'{review["prs"]} open Candle PRs, sorted daily')]
    for label, key, color, x in LANES:
        body.append(f'<rect class="k-{color}" x="{x - 38}" y="98" width="76" height="150" rx="10" '
                    f'fill-opacity=".07" stroke-opacity=".35"/>')
        body.append(f'<text class="{color}" x="{x}" y="270" font-size="12" font-weight="600" '
                    f'text-anchor="middle">{label} {review[key]}</text>')
    sx, sy = CHIP_START
    filled = [0] * len(LANES)
    for i, lane in enumerate(CHIP_LANES):
        _, _, color, x = LANES[lane]
        slot_y = 236 - filled[lane] * 17
        filled[lane] += 1
        dx, dy = x - sx, slot_y - sy
        a = 3 + i * 7.5
        css.append(
            f"@keyframes b{i}{{0%,{pct(a)}{{opacity:0;transform:translate(0,-8px)}}"
            f"{pct(a + 2)}{{opacity:1;transform:translate(0,0)}}"
            f"{pct(a + 4.5)}{{opacity:1;transform:translate({dx}px,0)}}"
            f"{pct(a + 8)},88%{{opacity:1;transform:translate({dx}px,{dy}px)}}"
            f"94%,100%{{opacity:0;transform:translate({dx}px,{dy}px)}}}}")
        body.append(f'<rect class="chip k-{color}" style="animation-name:b{i}" x="{sx - 26}" y="{sy - 6}" '
                    f'width="52" height="12" rx="6" fill-opacity=".22" stroke-width="1.5"/>')
    return "\n".join(css), "".join(body)


def lean_panel(lean: dict) -> tuple[str, str]:
    total = sum(lean.values())
    css = [".ln{animation-duration:%ss;animation-iteration-count:infinite;animation-fill-mode:both;"
           "animation-timing-function:ease-out}" % CYCLE,
           f"text.mono{{font-family:{MONO}}}"]
    body = [panel_title("Proofs in Lean 4", f"{total} theorems, three projects"),
            '<rect class="term" x="14" y="70" width="254" height="184" rx="8"/>',
            '<line class="s-line" x1="14" y1="90" x2="268" y2="90"/>',
            *(f'<circle class="mu" cx="{28 + 11 * j}" cy="80" r="3" opacity=".5"/>' for j in range(3))]

    def check(y: int) -> str:
        return f'<path class="sk-ok" d="M28 {y - 4}l3.5 3.5l6.5-7.5" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'

    rows = ['<text class="mono" x="28" y="114" font-size="12"><tspan class="mu">$</tspan>'
            '<tspan class="fg"> lake build</tspan></text>']
    y = 140
    for name, n in lean.items():
        rows.append(f'{check(y)}<text class="mono fg" x="46" y="{y}" font-size="12">{t(LEAN_NAMES.get(name, name))}</text>'
                    f'<text class="mono mu" x="254" y="{y}" font-size="12" text-anchor="end">{n}</text>')
        y += 22
    y += 4
    rows.append(f'{check(y)}<text class="mono fg" x="46" y="{y}" font-size="12">uses of sorry</text>'
                f'<text class="mono ok" x="254" y="{y}" font-size="12" text-anchor="end">0</text>')
    rows.append(f'<text class="mono ok" x="28" y="{y + 32}" font-size="12" font-weight="700">{total} theorems checked</text>')
    starts = [2 + j * (60 / (len(rows) - 1)) for j in range(len(rows))]
    for j, (row, a) in enumerate(zip(rows, starts)):
        css.append(f"@keyframes c{j}{{0%,{pct(a)}{{opacity:0;transform:translateY(4px)}}"
                   f"{pct(a + 3)},90%{{opacity:1;transform:translateY(0)}}95%,100%{{opacity:0;transform:translateY(0)}}}}")
        body.append(f'<g class="ln" style="animation-name:c{j}">{row}</g>')
    return "\n".join(css), "".join(body)


def work(d: dict) -> str:
    parts = [trials_panel(), review_panel(d["review"]), lean_panel(d["lean"])]
    css = "\n".join(c for c, _ in parts)
    css += """
@media (prefers-reduced-motion:reduce){
.dot,.chip,.ln{animation-delay:-8.4s;animation-play-state:paused}}"""
    body = "\n".join(
        f'<g transform="translate({x} 2)"><rect class="card" x="0" y="0" width="{PANEL_W}" height="{PANEL_H}" rx="14"/>{b}</g>'
        for x, (_, b) in zip(PANELS_X, parts))
    r = d["review"]
    label = (f"Drug development: ten compounds move through phase 1, 2 and 3; nine stop along the way and one is approved. "
             f"Open-source review: {r['prs']} open Candle pull requests sorted into fast ({r['fast']}), "
             f"standard ({r['standard']}) and careful ({r['careful']}) lanes. "
             f"Proofs in Lean 4: lake build checks {sum(d['lean'].values())} theorems, with no uses of sorry.")
    return svg(900, 300, label, css, body)


# --- buttons -----------------------------------------------------------------

LINKEDIN_BLUE = "#0a66c2"


def text_width(s: str, size: float) -> float:
    """Rough width of s in the system sans at weight 600. Buttons center their
    text, so a misestimate only shifts the padding."""
    def em(c: str) -> float:
        if c in "ijlI.,:;'|!() tf":
            return 0.3
        if c == "r":
            return 0.4
        if c in "mwMW":
            return 0.88
        return 0.72 if c.isupper() else 0.58
    return size * sum(em(c) for c in s)


def button(icon: str, label: str, sub: str = "") -> str:
    h, left, right, gap = 40, 42, 18, 6
    inner = text_width(label, 14) + (gap + 0.93 * text_width(sub, 13) if sub else 0)
    w = round(left + inner + right)
    cx = left + (w - left - right) / 2
    sub_span = (f'<tspan class="mu" font-size="13" font-weight="400" dx="{gap}">{t(sub)}</tspan>'
                if sub else "")
    body = (f'<rect class="card" x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{(h - 1) / 2}"/>{icon}'
            f'<text class="fg" x="{cx:.1f}" y="25" font-size="14" font-weight="600" text-anchor="middle">'
            f'{t(label)}{sub_span}</text>')
    style = (".logo-dark{display:none}"
             "@media (prefers-color-scheme:dark){.logo-light{display:none}.logo-dark{display:inline}}")
    return svg(w, h, f"{label} {sub}".strip(), style, body)


def buttons(d: dict) -> dict[str, str]:
    def logo(theme: str) -> str:
        b64 = base64.b64encode((ROOT / f"assets/logo-{theme}-48.webp").read_bytes()).decode()
        return (f'<image class="logo-{theme}" href="data:image/webp;base64,{b64}" '
                f'x="12" y="9" width="22" height="22"/>')

    merge = ('<g class="sk-pu" fill="none" stroke-width="1.7" stroke-linecap="round" transform="translate(15 12)">'
             '<circle cx="3" cy="3" r="2.2"/><circle cx="3" cy="13" r="2.2"/><circle cx="13" cy="8" r="2.2"/>'
             '<path d="M3 5.2v5.6M3 5.2c0 2.8 3 2.8 7.8 2.8"/></g>')
    lanes = ('<rect class="ok" x="15" y="13" width="16" height="3.2" rx="1.6"/>'
             '<rect class="wa" x="15" y="18.4" width="11" height="3.2" rx="1.6"/>'
             '<rect class="bad" x="15" y="23.8" width="6" height="3.2" rx="1.6"/>')
    linkedin = (f'<rect x="13" y="11" width="18" height="18" rx="4" fill="{LINKEDIN_BLUE}"/>'
                '<text x="22" y="24.5" font-size="12.5" font-weight="700" fill="#fff" text-anchor="middle">in</text>')
    return {
        "button-website": button(logo("light") + logo("dark"), "jesse.glass"),
        "button-linkedin": button(linkedin, "LinkedIn"),
        "button-candle": button(merge, "Candle", f'{d["merged_candle"]} PRs merged'),
        "button-review": button(lanes, "Candle review order", "daily"),
    }


# --- data --------------------------------------------------------------------

def search_count(query: str) -> int:
    out = subprocess.run(["gh", "api", "-X", "GET", "search/issues", "-f", f"q={query}", "--jq", ".total_count"],
                         capture_output=True, text=True, check=True)
    return int(out.stdout)


def refresh(d: dict) -> None:
    # The search index sometimes misses merged PRs; a merge can't be undone,
    # so never let a count go down.
    d["merged_upstream"] = max(d["merged_upstream"],
                               search_count("is:pr is:merged author:DrJesseGlass -user:DrJesseGlass"))
    d["merged_candle"] = max(d["merged_candle"],
                             search_count("is:pr is:merged author:DrJesseGlass repo:huggingface/candle"))
    page = urllib.request.urlopen(REPORT, timeout=30).read().decode()
    page = re.sub(r"(?s)<(style|script)\b.*?</\1>", " ", page)
    text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)))
    prs = re.search(r"(\d+) pull requests and \d+ open issues", text)
    lanes = {k: re.search(rf"{k.title()} lane: (\d+)", text) for k in ("fast", "standard", "careful")}
    if prs and all(lanes.values()):
        d["review"] = {"prs": int(prs[1]), **{k: int(m[1]) for k, m in lanes.items()}}
    else:
        print("warning: couldn't read the review-order report; kept its numbers", file=sys.stderr)


def make_logos(src: str) -> None:
    import colorsys
    from PIL import Image, ImageOps

    im = Image.open(src).convert("RGBA").resize((224, 224), Image.LANCZOS)
    im.save(ROOT / "assets/logo-dark.webp", quality=88, method=6)
    r, g, b, a = im.split()
    inv = ImageOps.invert(Image.merge("RGB", (r, g, b)))
    px = inv.load()
    for y in range(inv.height):
        for x in range(inv.width):
            h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in px[x, y]))
            px[x, y] = tuple(round(c * 255) for c in colorsys.hls_to_rgb((h + 0.5) % 1, l, s))
    light = inv.convert("RGBA")
    light.putalpha(a)
    light.save(ROOT / "assets/logo-light.webp", quality=88, method=6)
    for theme, logo in (("dark", im), ("light", light)):  # small ones for the buttons
        logo.resize((48, 48), Image.LANCZOS).save(ROOT / f"assets/logo-{theme}-48.webp", quality=90, method=6)


def main() -> None:
    args = sys.argv[1:]
    if "--logos" in args:
        make_logos(args[args.index("--logos") + 1])
    d = json.loads(DATA.read_text())
    if "--refresh" in args:
        refresh(d)
        DATA.write_text(json.dumps(d, indent=2) + "\n")
    outputs = {"header": header(d), "stats": stats(d), "work": work(d), **buttons(d)}
    for name, content in outputs.items():
        (ROOT / "assets" / f"{name}.svg").write_text(content)
        print(f"wrote assets/{name}.svg")


if __name__ == "__main__":
    main()
