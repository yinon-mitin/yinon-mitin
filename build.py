"""Build terminal.svg and README.md from session.py. Python stdlib only."""
import math
import random
from dataclasses import dataclass
from base64 import b64encode
from html import escape
from pathlib import Path
from urllib.parse import quote

from session import PALETTE, PROMPT, SESSION, TITLE, Step, line_text, plain_text

FIRST_PROMPT_MS = 300
BEFORE_TYPING_MS = 150
CHAR_MS = (18, 40)
RUN_DELAY_MS = 120
AFTER_OUTPUT_MS = 450


@dataclass
class StepTimes:
    prompt_at: float
    chars_at: list[float]
    run_at: float
    output_at: float


@dataclass
class Timeline:
    steps: list[StepTimes]
    final_prompt_at: float


def schedule(session: list[Step], seed: int = 7) -> Timeline:
    rng = random.Random(seed)
    steps = []
    prompt_at = FIRST_PROMPT_MS
    for step in session:
        t = prompt_at + BEFORE_TYPING_MS
        chars_at = []
        for i in range(len(step.command)):
            if i:
                t += rng.uniform(*CHAR_MS)
            chars_at.append(round(t, 1))
        run_at = round(t + RUN_DELAY_MS, 1)
        steps.append(StepTimes(prompt_at, chars_at, run_at, run_at))
        prompt_at = round(run_at + AFTER_OUTPUT_MS, 1)
    return Timeline(steps, prompt_at)


CW = 7.8          # grid cell width, px
LH = 21           # line height, px
PAD = 18          # side padding, px
BAR = 34          # title bar height, px
TOP = 14          # gap between title bar and first row, px
FONT = ('ui-monospace, SFMono-Regular, Menlo, Consolas, "DejaVu Sans Mono", '
        '"Liberation Mono", monospace')

CSS = f"""
text{{font-family:{FONT};font-size:13px}}
.a{{opacity:0;animation:on 0s linear forwards}}
.t,.f{{opacity:0}}
@keyframes on{{to{{opacity:1}}}}
@keyframes cur{{0%,99.9%{{opacity:1}}100%{{opacity:0}}}}
@keyframes blink{{0%,49.9%{{opacity:1}}50%,100%{{opacity:0}}}}
@media (prefers-reduced-motion: reduce){{
.a{{animation:none!important;opacity:1}}
.t{{animation:none!important;opacity:0}}
.f{{animation:none!important;opacity:1}}
}}
"""


def _x(col: float) -> float:
    return round(PAD + col * CW, 2)


def _baseline(row: int) -> float:
    return BAR + TOP + row * LH + 15


def _glyphs(text: str, col: int, row: int, colour: str, attrs: str = "") -> str:
    xs = " ".join(str(_x(col + i)) for i in range(len(text)))
    return (f'<text x="{xs}" y="{_baseline(row)}" fill="{PALETTE[colour]}"{attrs}>'
            f"{_nbsp(text)}</text>")


def _nbsp(text: str) -> str:
    """Escape text; plain spaces collapse in SVG and would shift the grid."""
    return escape(text, quote=False).replace(" ", "\u00a0")


def _cursor(col: int, row: int, cls: str, animation: str) -> str:
    return (f'<rect class="{cls}" x="{_x(col)}" y="{_baseline(row) - 12}" width="8" '
            f'height="15" fill="{PALETTE["text"]}" style="animation:{animation}"/>')


def _ms(value: float) -> str:
    return f"{round(value, 1)}ms"


def render_svg(session: list[Step], timeline: Timeline) -> str:
    longest = max(
        max(len(PROMPT + s.command) for s in session),
        max(len(line_text(line)) for s in session for line in s.output),
    )
    rows = sum(len(s.output) + 2 for s in session) + 1
    width = math.ceil(2 * PAD + longest * CW)
    height = BAR + TOP + rows * LH + TOP
    plen = len(PROMPT)

    body = []
    row = 0
    for step, st in zip(session, timeline.steps):
        body.append(f'<g class="a" style="animation-delay:{_ms(st.prompt_at)}">'
                    + _glyphs(PROMPT, 0, row, "prompt") + "</g>")
        for k, ch in enumerate(step.command):
            body.append(_glyphs(ch, plen + k, row, "text",
                                f' class="a" style="animation-delay:{_ms(st.chars_at[k])}"'))
        for k in range(len(step.command) + 1):
            start = st.prompt_at if k == 0 else st.chars_at[k - 1]
            end = st.chars_at[k] if k < len(step.command) else st.run_at
            body.append(_cursor(plen + k, row, "t",
                                f"cur {_ms(end - start)} linear {_ms(start)} forwards"))
        out = [f'<g class="a" style="animation-delay:{_ms(st.output_at)}">']
        for line in step.output:
            row += 1
            col = 0
            for text, colour in line:
                out.append(_glyphs(text, col, row, colour))
                col += len(text)
        out.append("</g>")
        body.append("".join(out))
        row += 2

    final = _ms(timeline.final_prompt_at)
    body.append(f'<g class="a" style="animation-delay:{final}">'
                + _glyphs(PROMPT, 0, row, "prompt") + "</g>")
    body.append(_cursor(plen, row, "f",
                        f"blink 1s linear {final} infinite"))

    frame = [
        f'<rect width="{width}" height="{height}" rx="8" fill="{PALETTE["bg"]}"/>',
        f'<rect width="{width}" height="{BAR + 8}" rx="8" fill="{PALETTE["bar"]}"/>',
        f'<rect y="{BAR}" width="{width}" height="8" fill="{PALETTE["bg"]}"/>',
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="8" '
        f'fill="none" stroke="#30363d"/>',
        '<circle cx="20" cy="17" r="5.5" fill="#ff5f56"/>',
        '<circle cx="38" cy="17" r="5.5" fill="#ffbd2e"/>',
        '<circle cx="56" cy="17" r="5.5" fill="#27c93f"/>',
        f'<text x="78" y="21" fill="{PALETTE["muted"]}" style="font-size:12px">'
        f"{_nbsp(TITLE)}</text>",
    ]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f"<style>{CSS}</style>" + "".join(frame) + "".join(body) + "</svg>\n"
    )


# simple-icons dropped the LinkedIn logo, so shields.io gets it as a data URI.
LINKEDIN_LOGO = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="white" '
    'd="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67'
    'H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28z'
    'M5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56'
    'v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45'
    'c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>'
)

CONTACTS = [  # (label, colour, logo, link)
    ("LinkedIn", "0A66C2",
     "data:image/svg+xml;base64," + b64encode(LINKEDIN_LOGO.encode()).decode(),
     "https://www.linkedin.com/in/yinon-mitin/"),
    ("Email", "EA4335", "gmail", "mailto:yinon.mitin@gmail.com"),
    ("Telegram", "26A5E4", "telegram", "https://t.me/yinon_mitin"),
]


def _badge(label: str, colour: str, logo: str) -> str:
    return (f"https://img.shields.io/badge/{label}-{colour}?style=for-the-badge"
            f"&amp;logo={quote(logo, safe='')}&amp;logoColor=white")


def render_readme(session: list[Step]) -> str:
    alt = " | ".join(line.strip() for line in plain_text(session).splitlines() if line.strip())
    badges = "\n".join(
        f'  <a href="{link}"><img src="{_badge(label, colour, logo)}" alt="{label}"></a>'
        for label, colour, logo, link in CONTACTS
    )
    return (
        f'<p align="center">\n  <img src="terminal.svg" width="100%" alt="{escape(alt)}">\n</p>\n\n'
        f'<p align="center">\n{badges}\n</p>\n'
    )


def main() -> None:
    root = Path(__file__).parent
    (root / "terminal.svg").write_text(render_svg(SESSION, schedule(SESSION)), encoding="utf-8")
    (root / "README.md").write_text(render_readme(SESSION), encoding="utf-8")


if __name__ == "__main__":
    main()
