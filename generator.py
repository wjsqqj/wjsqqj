#!/usr/bin/env python3
"""Generate wjsqqj's GitSkins Architectural Blueprint CAD profile suite.

Self-contained and deterministic: emits strict XML-validated Light (vellum)
and Dark (Prussian blueprint) SVG pairs plus README.md from real GitHub data.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

FONT_SANS = (
    '"Inter Tight", -apple-system, BlinkMacSystemFont, "Segoe UI", '
    '"Noto Sans CJK SC", Arial, sans-serif'
)
FONT_MONO = (
    '"JetBrains Mono", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'
)

THEMES = {
    "light": {
        "bg": "#F4F7FB",
        "panel": "#FFFFFF",
        "grid_minor": "#E3ECF6",
        "grid_major": "#C6D8ED",
        "line": "#0E2A4D",
        "line_soft": "#94B3D8",
        "text": "#0C2340",
        "text_sub": "#2C4C74",
        "text_muted": "#567499",
        "accent": "#1D5BB8",
        "cyan": "#0284C7",
        "teal": "#0F766E",
        "amber": "#B45309",
        "tag_bg": "#0E2A4D",
        "tag_fg": "#F4F7FB",
        "btn_pri_bg": "#0E2A4D",
        "btn_pri_fg": "#F4F7FB",
        "btn_sec_bg": "#FFFFFF",
        "schematic_bg": "#EDF3FA",
    },
    "dark": {
        "bg": "#0A1E38",
        "panel": "#0D2442",
        "grid_minor": "#112D52",
        "grid_major": "#1B4272",
        "line": "#5EA8F0",
        "line_soft": "#28558A",
        "text": "#ECF5FF",
        "text_sub": "#B3D4F7",
        "text_muted": "#72A2D4",
        "accent": "#38BDF8",
        "cyan": "#38BDF8",
        "teal": "#2DD4BF",
        "amber": "#FBBF24",
        "tag_bg": "#38BDF8",
        "tag_fg": "#07162A",
        "btn_pri_bg": "#38BDF8",
        "btn_pri_fg": "#07162A",
        "btn_sec_bg": "#0D2442",
        "schematic_bg": "#07162B",
    },
}


def grid_defs(uid: str, minor: str, major: str) -> str:
    return f"""  <defs>
    <pattern id="gmin-{uid}" width="12" height="12" patternUnits="userSpaceOnUse">
      <path d="M 12 0 L 0 0 0 12" fill="none" stroke="{minor}" stroke-width="0.6"/>
    </pattern>
    <pattern id="gmaj-{uid}" width="48" height="48" patternUnits="userSpaceOnUse">
      <rect width="48" height="48" fill="url(#gmin-{uid})"/>
      <path d="M 48 0 L 0 0 0 48" fill="none" stroke="{major}" stroke-width="0.9"/>
    </pattern>
  </defs>"""


def crosshair(cx: int, cy: int, color: str, r: int = 4) -> str:
    return (
        f'<g stroke="{color}" stroke-width="0.9" fill="none">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'
        f'<line x1="{cx - r - 3}" y1="{cy}" x2="{cx + r + 3}" y2="{cy}"/>'
        f'<line x1="{cx}" y1="{cy - r - 3}" x2="{cx}" y2="{cy + r + 3}"/>'
        f"</g>"
    )


def build_hero(mode: str) -> str:
    t = THEMES[mode]
    uid = f"hero-{mode}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="300" viewBox="0 0 846 300" role="img" aria-label="wjsqqj — Architectural Blueprint CAD Profile">
  <title>wjsqqj — Architectural Blueprint CAD Profile</title>
{grid_defs(uid, t["grid_minor"], t["grid_major"])}
  <style>
    @keyframes cadSweep {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    .cad-orbit {{
      transform-origin: 706px 136px;
      animation: cadSweep 24s linear infinite;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .cad-orbit {{ animation: none !important; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="845" height="299" fill="{t["bg"]}"/>
  <rect x="1" y="1" width="844" height="298" fill="url(#gmaj-{uid})"/>
  <rect x="0.5" y="0.5" width="845" height="299" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>
  <rect x="10.5" y="10.5" width="825" height="279" fill="none" stroke="{t["line_soft"]}" stroke-width="0.9"/>

  <line x1="10.5" y1="36.5" x2="835.5" y2="36.5" stroke="{t["line"]}" stroke-width="1"/>
  <text x="36" y="27" font-family='{FONT_MONO}' font-size="10.5" font-weight="700" fill="{t["accent"]}">DWG NO. WJ-CAD-01</text>
  <text x="204" y="27" font-family='{FONT_MONO}' font-size="10" fill="{t["text_muted"]}">REV 2026.11  ·  SCALE 1:1  ·  PROJ: ORTHO</text>
  <rect x="670" y="19.5" width="6" height="6" fill="{t["teal"]}"/>
  <text x="682" y="26.5" font-family='{FONT_MONO}' font-size="10" font-weight="600" fill="{t["text"]}">github.com/wjsqqj</text>

  <text x="150" y="9" font-family='{FONT_MONO}' font-size="7.5" fill="{t["text_muted"]}">A</text>
  <text x="360" y="9" font-family='{FONT_MONO}' font-size="7.5" fill="{t["text_muted"]}">B</text>
  <text x="570" y="9" font-family='{FONT_MONO}' font-size="7.5" fill="{t["text_muted"]}">C</text>
  <text x="740" y="9" font-family='{FONT_MONO}' font-size="7.5" fill="{t["text_muted"]}">D</text>

  <line x1="576.5" y1="36.5" x2="576.5" y2="232.5" stroke="{t["line_soft"]}" stroke-width="1" stroke-dasharray="4 3"/>
  <line x1="10.5" y1="232.5" x2="835.5" y2="232.5" stroke="{t["line"]}" stroke-width="1"/>

  <text x="28" y="61" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{t["accent"]}">SPECIFICATION // DEVELOPER IDENTITY</text>
  <g stroke="{t["line_soft"]}" stroke-width="0.8">
    <line x1="28" y1="73" x2="28" y2="85"/>
    <line x1="428" y1="73" x2="428" y2="85"/>
    <line x1="28" y1="78" x2="188" y2="78"/>
    <line x1="268" y1="78" x2="428" y2="78"/>
    <polygon points="28,78 34,75.5 34,80.5" fill="{t["line_soft"]}"/>
    <polygon points="428,78 422,75.5 422,80.5" fill="{t["line_soft"]}"/>
  </g>
  <text x="228" y="81.5" text-anchor="middle" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">400.0 mm</text>

  <text x="30" y="136" font-family='{FONT_SANS}' font-size="52" font-weight="800" letter-spacing="3.5" fill="none" stroke="{t["line_soft"]}" stroke-width="0.9">WJSQQJ</text>
  <text x="27" y="133" font-family='{FONT_SANS}' font-size="52" font-weight="800" letter-spacing="3.5" fill="{t["text"]}">WJSQQJ</text>
  <text x="28" y="158" font-family='{FONT_SANS}' font-size="13.5" font-weight="600" fill="{t["text_sub"]}">Open-source tools · Flutter apps · Rust CLIs</text>
  <text x="28" y="177" font-family='{FONT_MONO}' font-size="11" fill="{t["text_muted"]}">Dart · Rust · Go · Python  —  short drama, TV &amp; account tooling</text>

  <polygon points="28,191 542,191 552,201 552,220 28,220" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1"/>
  <text x="39" y="209.5" font-family='{FONT_MONO}' font-size="11" fill="{t["text"]}"><tspan fill="{t["accent"]}" font-weight="700">NOTE 01:</tspan> building aquan-duanju, zcode-switch &amp; open-source TV tools</text>

  <g transform="translate(0, 0)">
    <circle cx="706" cy="136" r="74" fill="none" stroke="{t["line_soft"]}" stroke-width="0.9"/>
    <circle cx="706" cy="136" r="56" fill="none" stroke="{t["line_soft"]}" stroke-width="0.8" stroke-dasharray="3 3"/>
    <circle cx="706" cy="136" r="34" fill="none" stroke="{t["accent"]}" stroke-width="0.9" stroke-opacity="0.7"/>
    <line x1="620" y1="136" x2="792" y2="136" stroke="{t["line_soft"]}" stroke-width="0.7" stroke-dasharray="4 3"/>
    <line x1="706" y1="52" x2="706" y2="220" stroke="{t["line_soft"]}" stroke-width="0.7" stroke-dasharray="4 3"/>
    <g class="cad-orbit">
      <path d="M 706 62 A 74 74 0 0 1 766 92" fill="none" stroke="{t["accent"]}" stroke-width="2"/>
      <circle cx="766" cy="92" r="2.8" fill="{t["accent"]}"/>
    </g>
    <text x="706" y="49" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.5" fill="{t["text_muted"]}">000°</text>
    <text x="807" y="139" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.5" fill="{t["text_muted"]}">090°</text>
    <text x="706" y="227" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.5" fill="{t["text_muted"]}">180°</text>
    <text x="604" y="139" text-anchor="middle" font-family='{FONT_MONO}' font-size="8.5" fill="{t["text_muted"]}">270°</text>
    <g stroke="{t["text"]}" stroke-width="1.3" fill="none" stroke-linejoin="round">
      <polygon points="706,96 742,116 742,156 706,176 670,156 670,116"/>
      <polyline points="670,116 706,136 742,116"/>
      <line x1="706" y1="136" x2="706" y2="176"/>
    </g>
    <g stroke="{t["accent"]}" stroke-width="1.1" fill="{t["accent"]}" fill-opacity="0.16">
      <polygon points="706,114 724,124 724,146 706,156 688,146 688,124"/>
    </g>
    <circle cx="706" cy="136" r="3.5" fill="{t["accent"]}"/>
    <text x="588" y="54" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">FIG 1.0 · ISO CORE</text>
  </g>

  {crosshair(22, 22, t["line_soft"], 3)}
  {crosshair(824, 22, t["line_soft"], 3)}
  {crosshair(824, 220, t["line_soft"], 3)}

  <text x="26" y="251" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">AUTHOR // HANDLE</text>
  <text x="26" y="274" font-family='{FONT_SANS}' font-size="16" font-weight="800" fill="{t["text"]}">wjsqqj</text>

  <line x1="224.5" y1="232.5" x2="224.5" y2="289.5" stroke="{t["line_soft"]}" stroke-width="1"/>
  <text x="240" y="251" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">FLAGSHIP SYSTEMS</text>
  <text x="240" y="274" font-family='{FONT_MONO}' font-size="16" font-weight="700" fill="{t["accent"]}">04 <tspan font-size="11.5" font-weight="600" fill="{t["text_sub"]}">VERIFIED</tspan></text>

  <line x1="432.5" y1="232.5" x2="432.5" y2="289.5" stroke="{t["line_soft"]}" stroke-width="1"/>
  <text x="448" y="251" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">PUBLIC REPOSITORIES</text>
  <text x="448" y="274" font-family='{FONT_MONO}' font-size="16" font-weight="700" fill="{t["text"]}">10 <tspan font-size="11.5" font-weight="600" fill="{t["text_sub"]}">OSS REPOS</tspan></text>

  <line x1="636.5" y1="232.5" x2="636.5" y2="289.5" stroke="{t["line_soft"]}" stroke-width="1"/>
  <text x="652" y="251" font-family='{FONT_MONO}' font-size="9" fill="{t["text_muted"]}">ECOSYSTEM // STARS</text>
  <text x="652" y="274" font-family='{FONT_MONO}' font-size="16" font-weight="700" fill="{t["teal"]}">124 <tspan font-size="11.5" font-weight="600" fill="{t["text_sub"]}">STARS EARNED</tspan></text>
</svg>
"""


def build_button(mode: str, idx: str, label: str, width: int, primary: bool = False) -> str:
    t = THEMES[mode]
    bg = t["btn_pri_bg"] if primary else t["btn_sec_bg"]
    fg = t["btn_pri_fg"] if primary else t["text"]
    idx_fg = t["btn_pri_fg"] if primary else t["accent"]
    stroke = t["accent"] if primary else t["line"]
    b = 8
    pts = f"0.5,0.5 {width - b - 0.5},0.5 {width - 0.5},{b + 0.5} {width - 0.5},31.5 0.5,31.5"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="32" viewBox="0 0 {width} 32" role="img" aria-label="{idx} {label}">
  <polygon points="{pts}" fill="{bg}" stroke="{stroke}" stroke-width="1"/>
  <text x="12" y="20" font-family='{FONT_MONO}' font-size="11" font-weight="700" fill="{idx_fg}">[{idx}] <tspan font-weight="600" fill="{fg}">{label}</tspan></text>
  <text x="{width - 12}" y="20" text-anchor="end" font-family='{FONT_MONO}' font-size="11" fill="{idx_fg}">&#8599;</text>
</svg>
"""


def build_section(mode: str, sec_code: str, title: str, right_tag: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="34" viewBox="0 0 846 34" role="img" aria-label="{sec_code} {title}">
  <line x1="0" y1="6.5" x2="846" y2="6.5" stroke="{t["line_soft"]}" stroke-width="1" stroke-dasharray="5 3"/>
  <polygon points="6,15 11,20 6,25 1,20" fill="{t["accent"]}"/>
  <text x="18" y="24" font-family='{FONT_MONO}' font-size="11" font-weight="700" fill="{t["accent"]}">{sec_code}</text>
  <text x="98" y="24" font-family='{FONT_SANS}' font-size="13.5" font-weight="700" letter-spacing="0.4" fill="{t["text"]}">{title}</text>
  <text x="846" y="24" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" fill="{t["text_muted"]}">[{right_tag}]</text>
</svg>
"""


def schematic_svg(kind: str, t: dict[str, str]) -> str:
    """Framed 76x64 CAD schematic tailored to each real project."""
    line = t["text"]
    acc = t["accent"]
    soft = t["line_soft"]
    teal = t["teal"]

    if kind == "switch":
        inner = (
            f'<rect x="330" y="64" width="30" height="19" fill="none" stroke="{line}" stroke-width="1.2"/>'
            f'<rect x="336" y="90" width="30" height="19" fill="none" stroke="{line}" stroke-width="1.2"/>'
            f'<circle cx="342" cy="73.5" r="2.4" fill="{acc}"/>'
            f'<circle cx="348" cy="99.5" r="2.4" fill="{teal}"/>'
            f'<line x1="363" y1="73.5" x2="386" y2="73.5" stroke="{acc}" stroke-width="1.2"/>'
            f'<polygon points="386,73.5 381,70.8 381,76.2" fill="{acc}"/>'
            f'<line x1="363" y1="99.5" x2="386" y2="99.5" stroke="{teal}" stroke-width="1.2"/>'
            f'<polygon points="386,99.5 381,96.8 381,102.2" fill="{teal}"/>'
        )
    elif kind == "duanju":
        inner = (
            f'<rect x="330" y="62" width="58" height="34" fill="none" stroke="{line}" stroke-width="1.2"/>'
            f'<rect x="334" y="66" width="50" height="26" fill="{t["schematic_bg"]}" stroke="{soft}" stroke-width="0.9"/>'
            f'<polygon points="352,72 352,86 366,79" fill="{acc}" fill-opacity="0.85"/>'
            f'<line x1="330" y1="104" x2="388" y2="104" stroke="{soft}" stroke-width="0.8" stroke-dasharray="2 2"/>'
            f'<line x1="340" y1="110" x2="378" y2="110" stroke="{teal}" stroke-width="1.2"/>'
            f'<circle cx="340" cy="110" r="2" fill="{teal}"/><circle cx="378" cy="110" r="2" fill="{teal}"/>'
        )
    elif kind == "bidkit":
        inner = (
            f'<rect x="334" y="62" width="44" height="52" fill="none" stroke="{line}" stroke-width="1.2"/>'
            f'<line x1="340" y1="72" x2="372" y2="72" stroke="{soft}" stroke-width="1"/>'
            f'<polyline points="340,84 344,88 350,80" fill="none" stroke="{teal}" stroke-width="1.3"/>'
            f'<line x1="354" y1="84" x2="372" y2="84" stroke="{soft}" stroke-width="1"/>'
            f'<polyline points="340,98 344,102 350,94" fill="none" stroke="{teal}" stroke-width="1.3"/>'
            f'<line x1="354" y1="98" x2="372" y2="98" stroke="{soft}" stroke-width="1"/>'
            f'<line x1="340" y1="108" x2="372" y2="108" stroke="{acc}" stroke-width="1.2"/>'
        )
    else:  # xiugou
        inner = (
            f'<polyline points="344,64 360,80 376,64" fill="none" stroke="{soft}" stroke-width="1.1"/>'
            f'<circle cx="360" cy="80" r="2.4" fill="{acc}"/>'
            f'<rect x="328" y="80" width="64" height="34" fill="none" stroke="{line}" stroke-width="1.2"/>'
            f'<rect x="332" y="84" width="56" height="26" fill="{t["schematic_bg"]}" stroke="{soft}" stroke-width="0.9"/>'
            f'<polygon points="352,90 352,104 364,97" fill="{acc}" fill-opacity="0.85"/>'
        )
    return (
        f'<rect x="322" y="56" width="76" height="64" fill="{t["schematic_bg"]}" stroke="{soft}" stroke-width="0.9"/>'
        f"{inner}"
        f'<text x="360" y="131" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="8" fill="{t["text_muted"]}">SCHEMATIC</text>'
    )


def build_card(
    mode: str,
    *,
    dwg: str,
    pill_w: int,
    title: str,
    link_label: str,
    line1: str,
    line2: str,
    spec: str,
    kind: str,
) -> str:
    t = THEMES[mode]
    uid = f"c-{kind}-{mode}"
    b = 7
    pts = f"14,12 {14 + pill_w - b},12 {14 + pill_w},{12 + b} {14 + pill_w},32 14,32"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="417" height="198" viewBox="0 0 417 198" role="img" aria-label="{dwg} {title}">
  <title>{dwg} {title}</title>
{grid_defs(uid, t["grid_minor"], t["grid_major"])}
  <rect x="0.5" y="0.5" width="416" height="197" fill="{t["bg"]}"/>
  <rect x="1" y="1" width="415" height="196" fill="url(#gmaj-{uid})"/>
  <rect x="0.5" y="0.5" width="416" height="197" fill="none" stroke="{t["line"]}" stroke-width="1.1"/>
  <rect x="6.5" y="6.5" width="404" height="185" fill="none" stroke="{t["line_soft"]}" stroke-width="0.7"/>
  <polygon points="{pts}" fill="{t["tag_bg"]}"/>
  <text x="22" y="25.5" font-family='{FONT_MONO}' font-size="10" font-weight="700" fill="{t["tag_fg"]}">{dwg}</text>
  <text x="398" y="25.5" text-anchor="end" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" fill="{t["text_sub"]}">{link_label} &#8599;</text>
  <line x1="14" y1="42.5" x2="402" y2="42.5" stroke="{t["line_soft"]}" stroke-width="0.9"/>
  <text x="18" y="74" font-family='{FONT_SANS}' font-size="21" font-weight="800" letter-spacing="-0.3" fill="{t["text"]}">{title}</text>
  <text x="18" y="100" font-family='{FONT_SANS}' font-size="12" fill="{t["text_sub"]}">{line1}</text>
  <text x="18" y="119" font-family='{FONT_SANS}' font-size="12" fill="{t["text_sub"]}">{line2}</text>
  {schematic_svg(kind, t)}
  <line x1="14" y1="156.5" x2="402" y2="156.5" stroke="{t["line_soft"]}" stroke-width="0.9" stroke-dasharray="3 3"/>
  <text x="18" y="176" font-family='{FONT_MONO}' font-size="10" fill="{t["text_muted"]}"><tspan fill="{t["accent"]}" font-weight="700">BOM:</tspan> {spec}</text>
  <text x="398" y="176" text-anchor="end" font-family='{FONT_MONO}' font-size="11.5" font-weight="700" fill="{t["accent"]}">&#8594;</text>
</svg>
"""


CARD_SPECS = [
    dict(
        fname="switch", dwg="DWG-01 · ACCOUNT SWITCH", pill_w=168,
        title="zcode-switch", link_label="wjsqqj/zcode-switch",
        line1="One-click switcher for ZCode accounts",
        line2="Quota display, claim &amp; encrypted export",
        spec="Rust · MIT · 91 stars · fork", kind="switch",
    ),
    dict(
        fname="duanju", dwg="DWG-02 · DRAMA PLAYER", pill_w=164,
        title="aquan-duanju", link_label="wjsqqj/aquan-duanju",
        line1="Flutter short-drama player for Android",
        line2="and Windows, with tag-triggered builds",
        spec="Dart · Flutter · Apache-2.0 · 33 stars · own", kind="duanju",
    ),
    dict(
        fname="bidkit", dwg="DWG-03 · AI BID TOOLKIT", pill_w=164,
        title="OpenBidKit_Yibiao", link_label="yibiao.pro",
        line1="AI bid writing with knowledge base",
        line2="duplicate &amp; rejection-risk checks",
        spec="Web · AGPL-3.0 · 0 stars · fork", kind="bidkit",
    ),
    dict(
        fname="xiugou", dwg="DWG-04 · MEDIA PLAYER", pill_w=158,
        title="xiugou-tv", link_label="wjsqqj/xiugou-tv",
        line1="Windows media aggregation player",
        line2="Flutter + JVM spider / TVBox plugins",
        spec="Flutter · JVM · GPL-3.0 · 0 stars · fork", kind="xiugou",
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
        hrefs = {
            "switch": "https://github.com/wjsqqj/zcode-switch",
            "duanju": "https://github.com/wjsqqj/aquan-duanju",
            "bidkit": "https://github.com/wjsqqj/OpenBidKit_Yibiao",
            "xiugou": "https://github.com/wjsqqj/xiugou-tv",
        }
        pairs.append(
            f'  <a href="{hrefs[card["fname"]]}">{picture("card-" + card["fname"], card["dwg"] + " " + card["title"], "49%")}</a>'
        )
    card_rows = "\n".join(f"<p>{pairs[i]}&nbsp;{pairs[i + 1]}</p>" for i in (0, 2))
    more = " · ".join(
        f'<a href="https://github.com/wjsqqj/{repo}">{repo}</a>'
        for repo in (
            "aggregator", "docker_image_pusher", "openhongguo", "guoappxxx",
            "moyin-creator", "appTv",
        )
    )
    return f"""<!-- Styled with GitSkins Profile Skin · Architectural Blueprint CAD · no external runtime -->

<p>
  <a href="https://github.com/wjsqqj">
    {picture("hero", "wjsqqj — Architectural Blueprint CAD profile sheet", "100%")}
  </a>
</p>

<div align="center">

<p>
  <a href="https://github.com/wjsqqj">{picture("btn-github", "[01] github.com/wjsqqj", "32")}</a>
  <a href="https://github.com/wjsqqj?tab=repositories">{picture("btn-repos", "[02] 10 public repos", "32")}</a>
  <a href="https://github.com/wjsqqj?tab=repositories&amp;sort=stargazers">{picture("btn-stars", "[03] 124 total stars", "32")}</a>
  <a href="https://yibiao.pro">{picture("btn-site", "[04] yibiao.pro", "32")}</a>
</p>

</div>

<p>{picture("sec-work", "SEC. A-A — Selected Repositories and Modules", "100%")}</p>

{card_rows}

<p>{picture("sec-activity", "SEC. B-B — Open Source Snapshot", "100%")}</p>

<sub>More repos: {more} &nbsp;|&nbsp; Drawn from real GitHub data — no schematic placeholders.</sub>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    files: dict[str, str] = {}
    for mode in ("light", "dark"):
        files[f"hero-{mode}.svg"] = build_hero(mode)
        files[f"btn-github-{mode}.svg"] = build_button(mode, "01", "github.com/wjsqqj", 200, primary=True)
        files[f"btn-repos-{mode}.svg"] = build_button(mode, "02", "10 public repos", 170)
        files[f"btn-stars-{mode}.svg"] = build_button(mode, "03", "124 total stars", 170)
        files[f"btn-site-{mode}.svg"] = build_button(mode, "04", "yibiao.pro", 150)
        files[f"sec-work-{mode}.svg"] = build_section(mode, "SEC. A-A", "SELECTED REPOS &amp; MODULES", "04 UNITS · SCALE 1:1")
        files[f"sec-activity-{mode}.svg"] = build_section(mode, "SEC. B-B", "OPEN SOURCE SNAPSHOT", "REAL DATA · AUTO")
        for card in CARD_SPECS:
            kwargs = {k: v for k, v in card.items() if k != "fname"}
            files[f"card-{card['fname']}-{mode}.svg"] = build_card(mode, **kwargs)

    for fname, content in files.items():
        ET.fromstring(content)
        (ASSETS / fname).write_text(content, encoding="utf-8", newline="\n")

    (ROOT / "README.md").write_text(build_readme(), encoding="utf-8", newline="\n")
    print(f"[blueprint-cad] Generated and XML-validated {len(files)} SVGs + README.md in {ROOT}")


if __name__ == "__main__":
    main()
