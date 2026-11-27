#!/usr/bin/env python3
"""Generate wjsqqj's GitSkins Swiss-Bauhaus Pixel Poster profile suite.

Self-contained and deterministic: emits strict XML-validated Light/Dark SVG
pairs plus README.md from the user's real GitHub avatar and repositories.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

FONT_SANS = (
    '"Inter Tight", -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", '
    '"Noto Sans CJK SC", "Helvetica Neue", Arial, sans-serif'
)
FONT_MONO = (
    '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'
)

# 9-row monumental pixel display font (Swiss-Bauhaus proportions).
GLYPHS_9: dict[str, list[str]] = {
    "W": ["##...##", "##...##", "##...##", "##...##", "##...##", "##.#.##", "##.#.##", "#######", ".#####."],
    "J": ["..####", "....##", "....##", "....##", "....##", "##..##", "##..##", ".####.", "..##.."],
    "S": [".#####.", "#######", "##.....", "##.....", ".#####.", ".....##", ".....##", "#######", ".#####."],
    "Q": [".#####.", "#######", "##...##", "##...##", "##...##", "##.#.##", "##..###", "#######", ".#####."],
    "0": [".#####.", "#######", "##...##", "##..###", "##.#.##", "###..##", "##...##", "#######", ".#####."],
    "1": ["..##..", ".###..", "####..", "..##..", "..##..", "..##..", "..##..", "######", "######"],
    "2": [".#####.", "#######", "##...##", "....##.", "..###..", ".###...", "##.....", "#######", "#######"],
    "3": [".#####.", "#######", "##...##", "...###.", "...###.", ".....##", "##...##", "#######", ".#####."],
    "4": ["....##.", "...###.", "..####.", ".##.##.", "##..##.", "#######", "#######", "....##.", "....##."],
    "5": ["#######", "#######", "##.....", "##.....", "######.", ".....##", ".....##", "#######", ".#####."],
    "6": [".#####.", "#######", "##.....", "##.....", "######.", "##...##", "##...##", "#######", ".#####."],
    "7": ["#######", "#######", ".....##", "....##.", "...##..", "..##...", "..##...", "..##...", "..##..."],
    "8": [".#####.", "#######", "##...##", "##...##", ".#####.", "##...##", "##...##", "#######", ".#####."],
    "9": [".#####.", "#######", "##...##", "##...##", ".######", ".....##", ".....##", "#######", ".#####."],
}


def fmt(n: float) -> str:
    s = f"{n:.1f}"
    return s[:-2] if s.endswith(".0") else s


def pixel_text_path(
    text: str, x: float, y: float, cw: float, ch: float, gap_cols: float = 2.0
) -> tuple[str, float]:
    """Build merged horizontal-run SVG path for 9-row pixel display text."""
    parts: list[str] = []
    cur_x = x
    for idx, char in enumerate(text):
        glyph = GLYPHS_9[char]
        cols = len(glyph[0])
        for r, row in enumerate(glyph):
            c = 0
            while c < cols:
                if row[c] == "#":
                    start = c
                    while c < cols and row[c] == "#":
                        c += 1
                    rx = cur_x + start * cw
                    ry = y + r * ch
                    rw = (c - start) * cw
                    parts.append(f"M{rx:.1f} {ry:.1f}h{rw:.1f}v{ch:.1f}h-{rw:.1f}z")
                else:
                    c += 1
        cur_x += cols * cw
        if idx < len(text) - 1:
            cur_x += gap_cols * cw
    return "".join(parts), cur_x - x


def grid_to_paths(
    grid: list[str], palette: dict[str, str], ox: float, oy: float, px: float
) -> str:
    """Convert a character pixel-art grid into color-grouped crisp SVG paths."""
    by_color: dict[str, list[str]] = {}
    for r, row in enumerate(grid):
        c = 0
        while c < len(row):
            sym = row[c]
            if sym != "." and sym in palette:
                start = c
                while c < len(row) and row[c] == sym:
                    c += 1
                rx = ox + start * px
                ry = oy + r * px
                rw = (c - start) * px
                by_color.setdefault(palette[sym], []).append(
                    f"M{fmt(rx)} {fmt(ry)}h{fmt(rw)}v{fmt(px)}h-{fmt(rw)}z"
                )
            else:
                c += 1
    out = [
        f'<path fill="{color}" d="{"".join(segs)}"/>'
        for color, segs in by_color.items()
    ]
    return '<g shape-rendering="crispEdges">' + "".join(out) + "</g>"


def weave_svg(
    kind: str, x: int, y: int, w: int, h: int, bg: str, fg: str, cell: int = 6
) -> str:
    """Generate crisp orthogonal pixel weave pattern."""
    cols = (w + cell - 1) // cell
    rows = (h + cell - 1) // cell

    def hit(r: int, c: int) -> bool:
        if kind == "plus":
            rm, cm = r % 6, c % 6
            return ((rm == 1 and cm in (0, 1, 2)) or (cm == 1 and rm in (0, 1, 2))) or (
                (rm == 4 and cm in (3, 4, 5)) or (cm == 4 and rm in (3, 4, 5))
            )
        if kind == "cross":
            return (r % 4 == 1) or (c % 4 == 1)
        if kind == "tartan":
            rm, cm = r % 4, c % 4
            if rm == 0:
                return cm in (2, 3)
            if rm == 1:
                return cm in (1, 2, 3)
            return cm in (0, 1)
        if kind == "basket":
            rm, cm = r % 8, c % 8
            if rm in (0, 2):
                return cm in (0, 1, 2, 3, 4, 6)
            if rm in (1, 3):
                return cm in (4, 6)
            if rm in (4, 6):
                return cm in (0, 2, 4, 5, 6, 7)
            return cm in (0, 2)
        raise ValueError(f"Unknown weave: {kind}")

    segs: list[str] = []
    for r in range(rows):
        ry = y + r * cell
        rh = min(cell, y + h - ry)
        c = 0
        while c < cols:
            if hit(r, c):
                start = c
                while c < cols and hit(r, c):
                    c += 1
                rx = x + start * cell
                rw = min((c - start) * cell, x + w - rx)
                segs.append(f"M{rx} {ry}h{rw}v{rh}h-{rw}z")
            else:
                c += 1
    return (
        f'<g shape-rendering="crispEdges">'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>'
        f'<path fill="{fg}" d="{"".join(segs)}"/>'
        f"</g>"
    )


# 28x28 pixel portrait quantized from the user's real GitHub avatar (?s=96).
AVATAR_PALETTE = {"0": "#C2D689", "1": "#F0F0F0"}
AVATAR_GRID = [
    "1111111111111111111111111111",
    "1111111111111111111111111111",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000000000000000000000011",
    "1100000111110000111110000011",
    "1100000111110000111110000011",
    "1100000111110000111110000011",
    "1100000111110000111110000011",
    "1111111000001111000001111111",
    "1111111000001111000001111111",
    "1111111000001111000001111111",
    "1111111000001111000001111111",
    "1111111000001111000001111111",
    "1111111000000000000001111111",
    "1111111000000000000001111111",
    "1111111000000000000001111111",
    "1111111000000000000001111111",
    "1111111000000000000001111111",
    "1111111111111111111111111111",
    "1111111111111111111111111111",
]
assert len(AVATAR_GRID) == 28 and all(len(r) == 28 for r in AVATAR_GRID)

# 16x16 bespoke emblems for the four real flagship repositories.
EMBLEM_SWITCH_PAL = {"W": "#FFFFFF", "B": "#2370E8", "Y": "#F5B700", "K": "#0A0A0A"}
EMBLEM_SWITCH = [
    "................",
    ".WWWWWWWWWWWWWW.",
    ".WKKKKKKKKKKKKW.",
    ".WKYYYYYYYYYYKW.",
    ".WKYYWWWWWWYYKW.",
    ".WKYYWBBBBWYYKW.",
    ".WKYYWBBBBWYYKW.",
    ".WKYYWWWWWWYYKW.",
    ".WKYYYYYYYYYYKW.",
    ".WKKKKKKKKKKKKW.",
    ".WWWWWWWWWWWWWW.",
    ".......BB.......",
    "....BBBBBBBB....",
    "....BBBBBBBB....",
    ".......BB.......",
    "................",
]
EMBLEM_PLAY_PAL = {"W": "#FFFFFF", "G": "#22C98A", "K": "#0A0A0A"}
EMBLEM_PLAY = [
    "................",
    "..KKKKKKKKKKKK..",
    "..KWWWWWWWWWWK..",
    "..KWGGGGGGGGWK..",
    "..KWGWWWWWGGWK..",
    "..KWGGWWWWGGWK..",
    "..KWGGGWWWGGWK..",
    "..KWGGGGWWGGWK..",
    "..KWGGGGGWGGWK..",
    "..KWGGGGGGGGWK..",
    "..KWGGGGGGGGWK..",
    "..KWWWWWWWWWWK..",
    "..KKKKKKKKKKKK..",
    "................",
    "................",
    "................",
]
EMBLEM_DOC_PAL = {"W": "#FFFFFF", "G": "#2BA676", "K": "#0A0A0A"}
EMBLEM_DOC = [
    "................",
    "...WWWWWWWWWW...",
    "...WKKKKKKKKW...",
    "...WKWWWWWWKW...",
    "...WKWWWWWWKW...",
    "...WKGGGGGGKW...",
    "...WKWWWWWWKW...",
    "...WKGGGGGGKW...",
    "...WKWWWWWWKW...",
    "...WKGGGGGGKW...",
    "...WKWWWWWWKW...",
    "...WKKKKKKKKW...",
    "...WWWWWWWWWW...",
    "................",
    "................",
    "................",
]
EMBLEM_TV_PAL = {"W": "#FFFFFF", "A": "#F5B700", "K": "#0A0A0A"}
EMBLEM_TV = [
    "................",
    "....A......A....",
    ".....A....A.....",
    "......A..A......",
    ".......AA.......",
    "..KKKKKKKKKKKK..",
    "..KWWWWWWWWWWK..",
    "..KWAAAAAAAAWK..",
    "..KWAWWWWWWAWK..",
    "..KWAWAAAAWAWK..",
    "..KWAWWWWWWAWK..",
    "..KWAAAAAAAAWK..",
    "..KWWWWWWWWWWK..",
    "..KKKKKKKKKKKK..",
    "................",
    "................",
]
for name, grid in [
    ("switch", EMBLEM_SWITCH),
    ("play", EMBLEM_PLAY),
    ("doc", EMBLEM_DOC),
    ("tv", EMBLEM_TV),
]:
    assert len(grid) == 16 and all(len(r) == 16 for r in grid), f"Bad emblem: {name}"

# Semantic Light / Dark token pairs (green accent harmonizes with the real avatar).
THEMES = {
    "light": {
        "bg": "#FAF9F5",
        "card_bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "border": "#0A0A0A",
        "rule_soft": "#D4D4D8",
        "text": "#0A0A0A",
        "text_sub": "#3F3F46",
        "text_muted": "#71717A",
        "hero_weave_bg": "#E4EFC4",
        "hero_weave_fg": "#C2D689",
        "portrait_bg": "#FFFDF8",
        "portrait_shadow": "#0A0A0A",
        "btn_primary_bg": "#0A0A0A",
        "btn_primary_fg": "#FFFFFF",
        "btn_primary_dot": "#C2D689",
        "btn_primary_border": "#0A0A0A",
        "btn_bg": "#FFFFFF",
        "btn_border": "#0A0A0A",
        "accent": "#6A8F1F",
    },
    "dark": {
        "bg": "#101115",
        "card_bg": "#101115",
        "surface": "#16181F",
        "border": "#2E313D",
        "rule_soft": "#232631",
        "text": "#F4F4F6",
        "text_sub": "#B4B6C2",
        "text_muted": "#7C8091",
        "hero_weave_bg": "#1C2616",
        "hero_weave_fg": "#31421F",
        "portrait_bg": "#181A22",
        "portrait_shadow": "#0A0A0A",
        "btn_primary_bg": "#C2D689",
        "btn_primary_fg": "#0A0A0A",
        "btn_primary_dot": "#0A0A0A",
        "btn_primary_border": "#2E313D",
        "btn_bg": "#14161C",
        "btn_border": "#2E313D",
        "accent": "#C2D689",
    },
}


def build_hero(mode: str) -> str:
    t = THEMES[mode]
    mini_mark, _ = pixel_text_path("WJSQQJ", 20.0, 11.0, 1.7, 1.6, gap_cols=2.0)
    big_mark, _ = pixel_text_path("WJSQQJ", 24.0, 106.0, 7.15, 6.8, gap_cols=2.0)
    right_weave = weave_svg(
        "plus", 589, 37, 256, 193, t["hero_weave_bg"], t["hero_weave_fg"], cell=6
    )
    portrait = grid_to_paths(AVATAR_GRID, AVATAR_PALETTE, 662, 68, 4)

    metrics = [
        ("#6A8F1F", "10", "Public Repos", "GitHub since 2021"),
        ("#2370E8", "124", "Total Stars", "across public repos"),
        ("#2BA676", "02", "Original Repos", "non-fork · Dart"),
        ("#F5B700", "2021", "GitHub Since", "building in public"),
    ]
    col_starts = [0, 212, 423, 634]
    metric_lines: list[str] = []
    for idx, (dot_color, val, label, sub) in enumerate(metrics):
        cx = col_starts[idx]
        if idx > 0:
            metric_lines.append(
                f'  <line x1="{cx + 0.5}" y1="230.5" x2="{cx + 0.5}" y2="293.5" stroke="{t["border"]}" stroke-width="1"/>'
            )
        pad_x = cx + 16
        metric_lines.append(
            f'  <rect x="{pad_x}" y="242" width="6" height="6" fill="{dot_color}" shape-rendering="crispEdges"/>'
        )
        m_path, m_w = pixel_text_path(val, float(pad_x), 254.0, 2.35, 2.6, gap_cols=1.2)
        metric_lines.append(
            f'  <path fill="{t["text"]}" shape-rendering="crispEdges" d="{m_path}"/>'
        )
        tx = int(round(pad_x + m_w + 10))
        metric_lines.append(
            f'  <text x="{tx}" y="263" font-family=\'{FONT_SANS}\' font-size="11.5" font-weight="700" fill="{t["text"]}">{label}</text>'
        )
        metric_lines.append(
            f'  <text x="{tx}" y="277" font-family=\'{FONT_SANS}\' font-size="10" fill="{t["text_muted"]}">{sub}</text>'
        )
    metrics_block = "\n".join(metric_lines)

    terminal = "$ building aquan-duanju, zcode-switch & open-source TV tools"
    cursor_x = 36 + int(len(terminal) * 6.6)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="294" viewBox="0 0 846 294" role="img" aria-label="wjsqqj — open-source developer | Flutter, Rust &amp; tooling">
  <title>wjsqqj — Open-Source Developer</title>
  <style>
    @keyframes calmPulse {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.2; }}
    }}
    @keyframes calmCursor {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.15; }}
    }}
    .avatar-pulse {{ animation: calmPulse 4.8s steps(1, end) infinite; }}
    .cursor {{ animation: calmCursor 1.4s steps(1, end) infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .avatar-pulse, .cursor {{ animation: none !important; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="845" height="293" fill="{t["bg"]}"/>
  {right_weave}
  <rect x="0.5" y="0.5" width="845" height="293" fill="none" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="0.5" y1="36.5" x2="845.5" y2="36.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="588.5" y1="36.5" x2="588.5" y2="230.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="0.5" y1="230.5" x2="845.5" y2="230.5" stroke="{t["border"]}" stroke-width="1"/>

  <path fill="{t["text"]}" shape-rendering="crispEdges" d="{mini_mark}"/>
  <text x="118" y="22.5" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">(wjsqqj · open-source developer)</text>
  <text x="572" y="22.5" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" fill="{t["text_sub"]}">(dart · rust · flutter)</text>

  <rect x="684.5" y="8.5" width="146" height="20" fill="{t["bg"] if mode == "dark" else "#FFFFFF"}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="693" y="15" width="7" height="7" fill="{t["accent"]}" shape-rendering="crispEdges"/>
  <text x="706" y="22" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" fill="{t["text"]}">github.com/wjsqqj</text>

  <text x="24" y="62" font-family='{FONT_SANS}' font-size="14" font-weight="600" fill="{t["text"]}">Open-source tools · Flutter apps · Rust CLIs</text>
  <text x="24" y="82" font-family='{FONT_SANS}' font-size="13" fill="{t["text_sub"]}">Dart · Rust · Go · Python  —  short drama, TV &amp; account tooling</text>
  <path fill="{t["text"]}" shape-rendering="crispEdges" d="{big_mark}"/>

  <rect x="24.5" y="186.5" width="538" height="28" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="36" y="204.5" font-family='{FONT_MONO}' font-size="11.5" fill="{t["text"]}"><tspan fill="{t["accent"]}" font-weight="700">$</tspan> building aquan-duanju, zcode-switch &amp; open-source TV tools</text>
  <rect class="cursor" x="{cursor_x}" y="194" width="7" height="13" fill="{t["text"]}" shape-rendering="crispEdges"/>

  <rect x="650" y="62" width="142" height="142" fill="{t["portrait_shadow"]}" shape-rendering="crispEdges"/>
  <rect x="646.5" y="58.5" width="142" height="142" fill="{t["portrait_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  {portrait}
  <text x="654" y="194" font-family='{FONT_MONO}' font-size="9.5" fill="{t["text_muted"]}">(wjsqqj)</text>
  <rect class="avatar-pulse" x="775" y="187" width="6" height="6" fill="{t["accent"]}" shape-rendering="crispEdges"/>

{metrics_block}
</svg>
"""


def build_button_primary(mode: str, label: str, width: int, aria: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="30" viewBox="0 0 {width} 30" role="img" aria-label="{aria}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="29" fill="{t["btn_primary_bg"]}" stroke="{t["btn_primary_border"]}" stroke-width="1"/>
  <rect x="11" y="12" width="6" height="6" fill="{t["btn_primary_dot"]}" shape-rendering="crispEdges"/>
  <text x="24" y="19" font-family='{FONT_MONO}' font-size="11.5" font-weight="700" fill="{t["btn_primary_fg"]}">{label} &#8599;</text>
</svg>
"""


def build_button_secondary(mode: str, tag: str, label: str, width: int, aria: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="30" viewBox="0 0 {width} 30" role="img" aria-label="{aria}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="29" fill="{t["btn_bg"]}" stroke="{t["btn_border"]}" stroke-width="1"/>
  <text x="11" y="19" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">({tag}) <tspan font-family='{FONT_SANS}' font-size="12" font-weight="600" fill="{t["text"]}">{label}</tspan></text>
  <text x="{width - 10}" y="19" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">&#8599;</text>
</svg>
"""


def build_section_header(mode: str, tag: str, title: str, right_note: str, accent: str, title_x: int) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="34" viewBox="0 0 846 34" role="img" aria-label="{title}">
  <line x1="0" y1="6.5" x2="846" y2="6.5" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="0" y="17" width="7" height="7" fill="{accent}" stroke="{t["border"]}" stroke-width="0.8" shape-rendering="crispEdges"/>
  <text x="15" y="25" font-family='{FONT_MONO}' font-size="11.5" font-weight="600" fill="{t["text_muted"]}">({tag})</text>
  <text x="{title_x}" y="25" font-family='{FONT_SANS}' font-size="14" font-weight="700" fill="{t["text"]}">{title}</text>
  <text x="846" y="25" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">({right_note})</text>
</svg>
"""


def build_card(mode: str, *, title: str, category: str, pill_w: int, link_label: str,
               line1: str, line2: str, spec: str, weave_kind: str,
               weave_light: tuple[str, str], weave_dark: tuple[str, str],
               dot_light: str, dot_dark: str, emblem_grid: list[str],
               emblem_pal: dict[str, str]) -> str:
    t = THEMES[mode]
    wbg, wfg = weave_light if mode == "light" else weave_dark
    dot = dot_light if mode == "light" else dot_dark
    weave = weave_svg(weave_kind, 1, 1, 415, 54, wbg, wfg, cell=6)
    emblem = grid_to_paths(emblem_grid, emblem_pal, 363.0, 7.0, 2.5)
    aria = f"{title} — {category.split(') ', 1)[-1]}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="417" height="194" viewBox="0 0 417 194" role="img" aria-label="{aria}">
  <title>{aria}</title>
  <rect x="0.5" y="0.5" width="416" height="193" fill="{t["card_bg"]}"/>
  {weave}
  <line x1="0.5" y1="54.5" x2="416.5" y2="54.5" stroke="{t["border"]}" stroke-width="1"/>
  <line x1="18" y1="154.5" x2="399" y2="154.5" stroke="{t["rule_soft"]}" stroke-width="1"/>
  <rect x="0.5" y="0.5" width="416" height="193" fill="none" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="16" y="16" width="{pill_w}" height="22" fill="#0A0A0A"/>
  <text x="24" y="30.5" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" fill="#FFFFFF">{category}</text>
  <rect x="361" y="5" width="44" height="44" fill="#0A0A0A"/>
  {emblem}
  <text x="18" y="84" font-family='{FONT_SANS}' font-size="20" font-weight="800" letter-spacing="-0.4" fill="{t["text"]}">{title}</text>
  <text x="399" y="82" text-anchor="end" font-family='{FONT_MONO}' font-size="11" font-weight="600" fill="{t["text_sub"]}">{link_label} &#8599;</text>
  <text x="18" y="110" font-family='{FONT_SANS}' font-size="12.5" fill="{t["text_sub"]}">{line1}</text>
  <text x="18" y="129" font-family='{FONT_SANS}' font-size="12.5" fill="{t["text_sub"]}">{line2}</text>
  <rect x="18" y="169" width="6" height="6" fill="{dot}" stroke="#0A0A0A" stroke-width="0.6" shape-rendering="crispEdges"/>
  <text x="31" y="176" font-family='{FONT_MONO}' font-size="10.5" fill="{t["text_muted"]}">{spec}</text>
  <text x="399" y="176" text-anchor="end" font-family='{FONT_MONO}' font-size="12" font-weight="700" fill="{t["text"]}">&#8594;</text>
</svg>
"""


CARD_SPECS = [
    dict(
        fname="switch", title="zcode-switch", category="(01) Account Switcher", pill_w=152,
        link_label="wjsqqj/zcode-switch",
        line1="One-click switcher for multiple ZCode accounts with",
        line2="quota display, daily claim &amp; encrypted export.",
        spec="Rust · MIT · 91 stars · fork", weave_kind="cross",
        weave_light=("#2370E8", "#5393F5"), weave_dark=("#1D4ED8", "#3B82F6"),
        dot_light="#2370E8", dot_dark="#1D4ED8",
        emblem_grid=EMBLEM_SWITCH, emblem_pal=EMBLEM_SWITCH_PAL,
    ),
    dict(
        fname="duanju", title="aquan-duanju", category="(02) Short Drama Player", pill_w=160,
        link_label="wjsqqj/aquan-duanju",
        line1="Flutter short-drama player for Android and Windows,",
        line2="with tag-triggered multi-platform builds.",
        spec="Dart · Flutter · Apache-2.0 · 33 stars · own", weave_kind="plus",
        weave_light=("#C2D689", "#9DBB5A"), weave_dark=("#31421F", "#567A2C"),
        dot_light="#6A8F1F", dot_dark="#C2D689",
        emblem_grid=EMBLEM_PLAY, emblem_pal=EMBLEM_PLAY_PAL,
    ),
    dict(
        fname="bidkit", title="OpenBidKit_Yibiao", category="(03) AI Bid Toolkit", pill_w=140,
        link_label="yibiao.pro",
        line1="Open-source AI bid writing: knowledge base, duplicate",
        line2="checks and rejection-risk scanning.",
        spec="Web · AGPL-3.0 · 0 stars · fork", weave_kind="tartan",
        weave_light=("#2BA676", "#2370E8"), weave_dark=("#1E825C", "#1D4ED8"),
        dot_light="#2BA676", dot_dark="#1E825C",
        emblem_grid=EMBLEM_DOC, emblem_pal=EMBLEM_DOC_PAL,
    ),
    dict(
        fname="xiugou", title="xiugou-tv", category="(04) Media Player", pill_w=136,
        link_label="wjsqqj/xiugou-tv",
        line1="Windows media aggregation player built with Flutter",
        line2="and a JVM spider layer for TVBox plugins.",
        spec="Flutter · JVM · GPL-3.0 · 0 stars · fork", weave_kind="basket",
        weave_light=("#F5B700", "#DE7E12"), weave_dark=("#D99B00", "#B45309"),
        dot_light="#F5B700", dot_dark="#D99B00",
        emblem_grid=EMBLEM_TV, emblem_pal=EMBLEM_TV_PAL,
    ),
]


def picture(name: str, alt: str, width: str = "100%") -> str:
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" '
        f'srcset="./assets/{name}-dark.svg">'
        f'<img src="./assets/{name}-light.svg" alt="{alt}" width="{width}"></picture>'
    )


def build_readme() -> str:
    pairs = []
    for card in CARD_SPECS:
        if card["fname"] == "switch":
            href = "https://github.com/wjsqqj/zcode-switch"
        elif card["fname"] == "duanju":
            href = "https://github.com/wjsqqj/aquan-duanju"
        elif card["fname"] == "bidkit":
            href = "https://github.com/wjsqqj/OpenBidKit_Yibiao"
        else:
            href = "https://github.com/wjsqqj/xiugou-tv"
        pairs.append(
            f'  <a href="{href}">{picture("card-" + card["fname"], card["title"] + " — real GitHub repository", "49%")}</a>'
        )
    card_rows = "\n".join(
        f"<p>{pairs[i]}&nbsp;{pairs[i + 1]}</p>" for i in (0, 2)
    )
    more = " · ".join(
        f'<a href="https://github.com/wjsqqj/{repo}">{repo}</a>'
        for repo in (
            "aggregator", "docker_image_pusher", "openhongguo", "guoappxxx",
            "moyin-creator", "appTv",
        )
    )
    return f"""<!-- Styled with GitSkins Profile Skin · Swiss-Bauhaus Pixel Poster · no external runtime -->

<p>
  <a href="https://github.com/wjsqqj">
    {picture("hero", "wjsqqj — Flutter, Rust and open-source developer", "100%")}
  </a>
</p>

<div align="center">

<p>
  <a href="https://github.com/wjsqqj">{picture("btn-github", "Visit wjsqqj on GitHub", "30")}</a>
  <a href="https://github.com/wjsqqj?tab=repositories">{picture("btn-repos", "10 public repositories", "30")}</a>
  <a href="https://github.com/wjsqqj?tab=repositories&amp;sort=stargazers">{picture("btn-stars", "124 total stars", "30")}</a>
  <a href="https://yibiao.pro">{picture("btn-site", "yibiao.pro", "30")}</a>
</p>

</div>

<p>{picture("sec-work", "Selected Repositories and Tools", "100%")}</p>

{card_rows}

<p>{picture("sec-activity", "Open Source Snapshot", "100%")}</p>

<sub>More repos: {more} &nbsp;|&nbsp; Avatar, stats and repositories are real GitHub data — no demo entries.</sub>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    files: dict[str, str] = {}

    for mode in ("light", "dark"):
        files[f"hero-{mode}.svg"] = build_hero(mode)
        files[f"btn-github-{mode}.svg"] = build_button_primary(mode, "github.com/wjsqqj", 190, "github.com/wjsqqj")
        files[f"btn-repos-{mode}.svg"] = build_button_secondary(mode, "repos", "10 public repos", 168, "10 public repositories")
        files[f"btn-stars-{mode}.svg"] = build_button_secondary(mode, "stars", "124 total stars", 168, "124 total stars")
        files[f"btn-site-{mode}.svg"] = build_button_secondary(mode, "site", "yibiao.pro", 150, "yibiao.pro")
        files[f"sec-work-{mode}.svg"] = build_section_header(mode, "projects", "Selected Repos &amp; Tools", "04 real repos", "#2370E8", 94)
        files[f"sec-activity-{mode}.svg"] = build_section_header(mode, "profile", "Open Source Snapshot", "auto-curated", "#2BA676", 130)
        for card in CARD_SPECS:
            kwargs = {k: v for k, v in card.items() if k != "fname"}
            files[f"card-{card['fname']}-{mode}.svg"] = build_card(mode, **kwargs)

    for name, content in files.items():
        ET.fromstring(content)
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")

    readme = build_readme()
    (ROOT / "README.md").write_text(readme, encoding="utf-8", newline="\n")
    print(f"Generated and XML-validated {len(files)} SVGs + README.md in {ROOT}")


if __name__ == "__main__":
    main()
