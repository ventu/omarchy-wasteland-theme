#!/usr/bin/env python3
"""Generate the Wasteland zone wallpapers (backgrounds/zone-<n>-<name>.png).

Original artwork, drawn as SVG from the colours in extras/auras.conf and
rendered with rsvg-convert. Each zone is loosely inspired by the mood of a
faction from the Fallout games; no game artwork, logos or emblems are used.

    python3 tools/make-zone-wallpapers.py            # all zones, 2880x1800
    python3 tools/make-zone-wallpapers.py --out DIR  # write somewhere else
    python3 tools/make-zone-wallpapers.py --svg-only # SVG sources instead of PNGs

Deterministic: the same input always gives the same images.
"""
import argparse
import math
import os
import random
import re
import subprocess
import sys

W, H = 2880, 1800
FONT = "JetBrainsMono Nerd Font, JetBrains Mono, monospace"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ["steel-order", "desert-republic", "bronze-legion",
         "shadow-directorate", "harbor-militia", "clean-room"]


def read_auras(path):
    auras = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # A comment is "# " after whitespace; colours (#rrggbb) have no space.
            body = re.split(r"\s#\s", line, maxsplit=1)[0].split()
            name, accent, glow, muted, rule = body[:5]
            auras[name] = dict(accent=accent, glow=glow, muted=muted, line=rule,
                               label=" ".join(body[5:]))
    return auras


def mix(a, b, t):
    """Blend two #rrggbb colours (t=0 gives a, t=1 gives b)."""
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02x" % round(x + (y - x) * t) for x, y in zip(pa, pb))


def frame(bg_top, bg_bottom, c, body, title, subtitle, serial):
    """Shared layout: gradient, scanlines, vignette, HUD rules and labels."""
    a = c["accent"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{bg_top}"/><stop offset="1" stop-color="{bg_bottom}"/>
    </linearGradient>
    <radialGradient id="vignette" cx="0.5" cy="0.5" r="0.75">
      <stop offset="0.55" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity="0.6"/>
    </radialGradient>
    <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{a}" stop-opacity="0.16"/>
      <stop offset="1" stop-color="{a}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="6" height="6" patternUnits="userSpaceOnUse">
      <rect width="6" height="2" fill="#000" fill-opacity="0.22"/>
    </pattern>
  </defs>
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <ellipse cx="{W * 0.62:.0f}" cy="{H * 0.47:.0f}" rx="1250" ry="900" fill="url(#glow)"/>
{body}
  <rect width="{W}" height="{H}" fill="url(#scan)"/>
  <rect width="{W}" height="{H}" fill="url(#vignette)"/>
  <g font-family="{FONT}" fill="{c['muted']}" font-size="30" letter-spacing="6">
    <line x1="150" y1="1528" x2="1050" y2="1528" stroke="{c['line']}" stroke-width="4"/>
    <text x="150" y="1494" font-size="76" letter-spacing="18" fill="{c['glow']}" fill-opacity="0.85">{title}</text>
    <text x="150" y="1584">{subtitle}</text>
    <text x="{W - 150}" y="1584" text-anchor="end" fill-opacity="0.7">{serial}</text>
  </g>
</svg>
"""


# ---- Zone 1: Steel Order. Riveted armour plates and a chevron shield. ----
def steel_order(c):
    a, g, rule = c["accent"], c["glow"], c["line"]
    parts = []
    # Diagonal plate seams with rivets.
    for i in range(-4, 12):
        x0 = i * 420
        parts.append(f'<line x1="{x0}" y1="0" x2="{x0 + 900}" y2="{H}" stroke="#000" stroke-opacity="0.45" stroke-width="10"/>')
        parts.append(f'<line x1="{x0 + 6}" y1="0" x2="{x0 + 906}" y2="{H}" stroke="#ffffff" stroke-opacity="0.04" stroke-width="3"/>')
        for k in range(1, 9):
            t = k / 9
            x, y = x0 + 900 * t + 26, H * t
            parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="#000" fill-opacity="0.5"/>'
                         f'<circle cx="{x - 2:.0f}" cy="{y - 2:.0f}" r="5" fill="#ffffff" fill-opacity="0.06"/>')
    # Hazard band, low on the right.
    stripes = "".join(f'<polygon points="{x},0 {x + 60},0 {x + 20},70 {x - 40},70" fill="{rule}" fill-opacity="0.55"/>'
                      for x in range(0, 1400, 120))
    parts.append(f'<g transform="translate({W - 1500},{H - 330})">{stripes}</g>')
    # Shield: heater outline, double border, rivets, three chevrons.
    cx, cy = W * 0.62, H * 0.44
    shield = ("M -300,-340 L 300,-340 L 300,-20 C 300,200 140,330 0,400 "
              "C -140,330 -300,200 -300,-20 Z")
    chev = "".join(
        f'<path d="M -190,{y} L 0,{y - 120} L 190,{y} L 190,{y + 55} L 0,{y - 65} L -190,{y + 55} Z" fill="{a}"/>'
        for y in (-60, 60, 180))
    rivets = "".join(f'<circle cx="{x}" cy="-300" r="12" fill="{g}" fill-opacity="0.7"/>' for x in (-250, -125, 0, 125, 250))
    parts.append(f'''<g transform="translate({cx:.0f},{cy:.0f})">
    <path d="{shield}" fill="#0b0c0e" fill-opacity="0.7" stroke="{a}" stroke-width="14"/>
    <path d="{shield}" transform="scale(0.88)" fill="none" stroke="{rule}" stroke-width="6"/>
    {rivets}{chev}
  </g>''')
    return "\n".join(parts)


# ---- Zone 2: Desert Republic. Sun, mesas and a striped banner with stars. ----
def desert_republic(c):
    a, g, rule = c["accent"], c["glow"], c["line"]
    rnd = random.Random(2)
    parts = [f'<circle cx="{W * 0.62:.0f}" cy="980" r="330" fill="{a}" fill-opacity="0.18"/>',
             f'<circle cx="{W * 0.62:.0f}" cy="980" r="250" fill="{g}" fill-opacity="0.22"/>']
    # Heat haze lines across the sun.
    for y in range(820, 1140, 34):
        parts.append(f'<rect x="{W * 0.62 - 360:.0f}" y="{y}" width="720" height="8" fill="#000" fill-opacity="0.18"/>')
    # Two mesa ridges.
    for depth, base, col, op in ((0, 1150, mix(a, "#000000", 0.75), 0.9), (1, 1260, mix(a, "#000000", 0.86), 1)):
        pts, x = [(0, H)], 0
        y = base
        while x < W:
            step = rnd.randint(140, 320)
            if rnd.random() < 0.35:  # flat-topped mesa
                top = base - rnd.randint(120, 260)
                pts += [(x, y), (x + 60, top), (x + step, top), (x + step + 60, base)]
                y = base
            else:
                y = base - rnd.randint(0, 70)
                pts.append((x, y))
            x += step + 60
        pts += [(W, base), (W, H)]
        parts.append(f'<polygon points="{" ".join(f"{px},{py}" for px, py in pts)}" fill="{col}" fill-opacity="{op}"/>')
    # Banner: pole, seven stripes, a canton of five stars. Gently tattered.
    bx, by, bw, bh = W * 0.24, 430, 640, 400
    stripes = "".join(
        f'<rect x="0" y="{i * bh / 7:.1f}" width="{bw}" height="{bh / 7 + 1:.1f}" fill="{a if i % 2 == 0 else mix(rule, "#000000", 0.2)}"/>'
        for i in range(7))

    def star(x, y, r):
        p = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.42
            p.append(f"{x + rr * math.cos(ang):.1f},{y + rr * math.sin(ang):.1f}")
        return f'<polygon points="{" ".join(p)}" fill="{g}"/>'
    stars = "".join(star(36 + i * 50, 58, 18) for i in range(5))
    tatters = f'<path d="M {bw},0 L {bw - 30},60 L {bw},120 L {bw - 50},190 L {bw},260 L {bw - 25},330 L {bw},{bh} L {bw + 10},{bh} L {bw + 10},0 Z" fill="{mix(a, "#000000", 0.82)}"/>'
    parts.append(f'''<g transform="translate({bx:.0f},{by})">
    <rect x="-18" y="-60" width="14" height="1000" fill="{mix(a, "#000000", 0.55)}"/>
    <g transform="skewY(4)" opacity="0.85">{stripes}
      <rect x="0" y="0" width="280" height="{bh * 3 / 7:.0f}" fill="{mix(rule, "#000000", 0.35)}"/>{stars}</g>
    {tatters}
  </g>''')
    return "\n".join(parts)


# ---- Zone 3: Bronze Legion. Laurel wreath, numerals, columns, sun rays. ----
def bronze_legion(c):
    a, g, rule = c["accent"], c["glow"], c["line"]
    cx, cy = W * 0.62, H * 0.45
    parts = []
    for k in range(36):  # faint sunburst
        ang = k * math.pi / 18
        x2, y2 = cx + 2400 * math.cos(ang), cy + 2400 * math.sin(ang)
        x3, y3 = cx + 2400 * math.cos(ang + 0.05), cy + 2400 * math.sin(ang + 0.05)
        parts.append(f'<polygon points="{cx:.0f},{cy:.0f} {x2:.0f},{y2:.0f} {x3:.0f},{y3:.0f}" fill="{a}" fill-opacity="0.045"/>')
    # Fluted columns at both edges.
    for x in (80, 330, W - 560, W - 310):
        flutes = "".join(f'<rect x="{x + 18 + i * 34}" y="260" width="12" height="1180" fill="#000" fill-opacity="0.35"/>' for i in range(6))
        parts.append(f'<rect x="{x}" y="260" width="230" height="1180" fill="{mix(a, "#000000", 0.78)}"/>{flutes}'
                     f'<rect x="{x - 30}" y="210" width="290" height="60" fill="{mix(a, "#000000", 0.7)}"/>'
                     f'<rect x="{x - 30}" y="1430" width="290" height="60" fill="{mix(a, "#000000", 0.7)}"/>')
    # Laurel wreath: two arcs of leaves.
    leaves = []
    for side in (-1, 1):
        for i in range(16):
            t = i / 15
            ang = math.radians(110 + 140 * t) if side < 0 else math.radians(70 - 140 * t)
            r = 360
            x, y = r * math.cos(ang), r * math.sin(ang)
            rot = math.degrees(ang) + (90 if side < 0 else -90) + side * 35
            leaves.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="58" ry="20" transform="rotate({rot:.0f} {x:.0f} {y:.0f})" fill="{a}"/>')
            leaves.append(f'<ellipse cx="{x * 0.86:.0f}" cy="{y * 0.86:.0f}" rx="46" ry="15" transform="rotate({rot + side * 40:.0f} {x * 0.86:.0f} {y * 0.86:.0f})" fill="{g}" fill-opacity="0.6"/>')
    parts.append(f'''<g transform="translate({cx:.0f},{cy:.0f})">
    <circle r="250" fill="#000" fill-opacity="0.35" stroke="{rule}" stroke-width="10"/>
    {''.join(leaves)}
    <path d="M -40,330 Q 0,380 40,330" fill="none" stroke="{rule}" stroke-width="16"/>
    <text y="62" text-anchor="middle" font-family="{FONT}" font-size="190" font-weight="bold" letter-spacing="12" fill="{g}">XVII</text>
  </g>''')
    return "\n".join(parts)


# ---- Zone 4: Shadow Directorate. Radar scope, grid, blips, stamp. ----
def shadow_directorate(c):
    a, g, rule = c["accent"], c["glow"], c["line"]
    cx, cy = W * 0.62, H * 0.46
    parts = []
    for x in range(0, W, 120):
        parts.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{rule}" stroke-opacity="0.35" stroke-width="2"/>')
    for y in range(0, H, 120):
        parts.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{rule}" stroke-opacity="0.35" stroke-width="2"/>')
    rings = "".join(f'<circle r="{r}" fill="none" stroke="{a}" stroke-opacity="{0.25 + 0.1 * (r == 560)}" stroke-width="{4 if r == 560 else 3}"/>' for r in (140, 280, 420, 560))
    ticks = "".join(
        f'<line x1="{560 * math.cos(math.radians(d)):.0f}" y1="{560 * math.sin(math.radians(d)):.0f}" '
        f'x2="{(590 if d % 30 == 0 else 575) * math.cos(math.radians(d)):.0f}" y2="{(590 if d % 30 == 0 else 575) * math.sin(math.radians(d)):.0f}" stroke="{a}" stroke-width="3"/>'
        for d in range(0, 360, 6))
    sweep = "".join(
        f'<path d="M0,0 L {560 * math.cos(math.radians(-60 + k * 2)):.0f},{560 * math.sin(math.radians(-60 + k * 2)):.0f} '
        f'A560,560 0 0 1 {560 * math.cos(math.radians(-58 + k * 2)):.0f},{560 * math.sin(math.radians(-58 + k * 2)):.0f} Z" fill="{g}" fill-opacity="{0.012 * k:.3f}"/>'
        for k in range(1, 21))
    rnd = random.Random(4)
    blips = "".join(
        f'<circle cx="{r * math.cos(t):.0f}" cy="{r * math.sin(t):.0f}" r="{rnd.choice((8, 10, 14))}" fill="{g}" fill-opacity="{rnd.uniform(0.5, 0.95):.2f}"/>'
        for r, t in ((rnd.uniform(90, 540), rnd.uniform(0, 2 * math.pi)) for _ in range(9)))
    parts.append(f'''<g transform="translate({cx:.0f},{cy:.0f})">
    <circle r="560" fill="#000" fill-opacity="0.45"/>{rings}{ticks}
    <line x1="-600" y1="0" x2="600" y2="0" stroke="{a}" stroke-opacity="0.35" stroke-width="2"/>
    <line x1="0" y1="-600" x2="0" y2="600" stroke="{a}" stroke-opacity="0.35" stroke-width="2"/>
    {sweep}{blips}
    <line x1="0" y1="0" x2="{560 * math.cos(math.radians(-20)):.0f}" y2="{560 * math.sin(math.radians(-20)):.0f}" stroke="{g}" stroke-width="5"/>
  </g>''')
    parts.append(f'''<g transform="translate({W * 0.25:.0f},{H * 0.3:.0f}) rotate(-12)" font-family="{FONT}" font-weight="bold">
    <rect x="-330" y="-90" width="660" height="130" fill="none" stroke="{rule}" stroke-width="10" stroke-opacity="0.9"/>
    <text y="12" text-anchor="middle" font-size="84" letter-spacing="14" fill="{rule}" fill-opacity="0.95">CLASSIFIED</text>
  </g>''')
    return "\n".join(parts)


# ---- Zone 5: Harbor Militia. Radio mast, signal arcs, harbour water, flare. ----
def harbor_militia(c):
    a, g, rule = c["accent"], c["glow"], c["line"]
    mx, base, top = W * 0.64, 1320, 330
    parts = []
    # Water: horizontal ripples below the horizon.
    rnd = random.Random(5)
    parts.append(f'<rect x="0" y="{base}" width="{W}" height="{H - base}" fill="{mix(rule, "#000000", 0.75)}"/>')
    for y in range(base + 20, H, 26):
        for _ in range(7):
            x = rnd.randint(0, W)
            if 1440 < y < 1620 and (x < 1150 or x > W - 900):
                continue  # keep the labels clear
            parts.append(f'<rect x="{x}" y="{y}" width="{rnd.randint(80, 360)}" height="5" fill="{a}" fill-opacity="{rnd.uniform(0.05, 0.16):.2f}"/>')
    # Lattice mast.
    halfw = lambda y: 22 + (y - top) / (base - top) * 120
    lattice = [f'<line x1="{mx - halfw(top):.0f}" y1="{top}" x2="{mx - halfw(base):.0f}" y2="{base}" stroke="{a}" stroke-width="10"/>',
               f'<line x1="{mx + halfw(top):.0f}" y1="{top}" x2="{mx + halfw(base):.0f}" y2="{base}" stroke="{a}" stroke-width="10"/>']
    ys = list(range(top, base + 1, 70))
    for y0, y1 in zip(ys, ys[1:]):
        lattice.append(f'<line x1="{mx - halfw(y0):.0f}" y1="{y0}" x2="{mx + halfw(y1):.0f}" y2="{y1}" stroke="{a}" stroke-opacity="0.7" stroke-width="5"/>')
        lattice.append(f'<line x1="{mx + halfw(y0):.0f}" y1="{y0}" x2="{mx - halfw(y1):.0f}" y2="{y1}" stroke="{a}" stroke-opacity="0.7" stroke-width="5"/>')
        lattice.append(f'<line x1="{mx - halfw(y1):.0f}" y1="{y1}" x2="{mx + halfw(y1):.0f}" y2="{y1}" stroke="{a}" stroke-opacity="0.8" stroke-width="5"/>')
    parts += lattice
    parts.append(f'<line x1="{mx:.0f}" y1="{top - 140}" x2="{mx:.0f}" y2="{top}" stroke="{a}" stroke-width="8"/>'
                 f'<circle cx="{mx:.0f}" cy="{top - 150}" r="16" fill="{g}"/>')
    # Signal arcs on both sides of the mast tip.
    for i, r in enumerate((120, 220, 330, 450)):
        op = 0.8 - i * 0.17
        for s in (-1, 1):
            x1, y1 = mx + s * r * math.cos(math.radians(40)), top - 150 - r * math.sin(math.radians(40))
            x2, y2 = mx + s * r * math.cos(math.radians(-40)), top - 150 - r * math.sin(math.radians(-40))
            parts.append(f'<path d="M {x1:.0f},{y1:.0f} A {r},{r} 0 0 {1 if s > 0 else 0} {x2:.0f},{y2:.0f}" fill="none" stroke="{g}" stroke-opacity="{op:.2f}" stroke-width="9" stroke-linecap="round"/>')
    # Flare: a dotted arc rising from the left with a bright head.
    pts = [(W * 0.12 + i * 40, base - 40 - 900 * math.sin(math.pi * i / 46)) for i in range(0, 30)]
    parts.append("".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3 + i * 0.25:.1f}" fill="{g}" fill-opacity="{0.15 + i * 0.025:.2f}"/>' for i, (x, y) in enumerate(pts)))
    hx, hy = pts[-1]
    parts.append(f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="70" fill="{g}" fill-opacity="0.12"/><circle cx="{hx:.0f}" cy="{hy:.0f}" r="20" fill="{g}"/>')
    return "\n".join(parts)


# ---- Zone 6: Clean Room. Hex tiles, molecule network, sealed hex door. ----
def clean_room(c):
    a, g, rule = c["accent"], c["glow"], c["line"]
    parts = []
    s = 70  # hex size
    hexagon = lambda x, y, r: " ".join(f"{x + r * math.cos(math.radians(60 * k + 30)):.1f},{y + r * math.sin(math.radians(60 * k + 30)):.1f}" for k in range(6))
    dx, dy = s * math.sqrt(3), s * 1.5
    row = 0
    y = 0.0
    while y < H + s:
        x = (dx / 2 if row % 2 else 0)
        while x < W + s:
            parts.append(f'<polygon points="{hexagon(x, y, s - 4)}" fill="none" stroke="{rule}" stroke-opacity="0.45" stroke-width="2"/>')
            x += dx
        y += dy
        row += 1
    rnd = random.Random(6)
    cx, cy = W * 0.62, H * 0.45
    nodes = [(cx + rnd.uniform(-900, 900), cy + rnd.uniform(-520, 520)) for _ in range(22)]
    for i, (x1, y1) in enumerate(nodes):
        near = sorted(nodes, key=lambda p: (p[0] - x1) ** 2 + (p[1] - y1) ** 2)[1:3]
        for x2, y2 in near:
            parts.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{a}" stroke-opacity="0.35" stroke-width="4"/>')
    for x, y in nodes:
        parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="16" fill="{mix(a, "#000000", 0.6)}" stroke="{a}" stroke-width="4"/>')
    parts.append(f'''<g transform="translate({cx:.0f},{cy:.0f})">
    <polygon points="{hexagon(0, 0, 330)}" fill="#000" fill-opacity="0.55" stroke="{a}" stroke-width="14"/>
    <polygon points="{hexagon(0, 0, 280)}" fill="none" stroke="{rule}" stroke-width="6"/>
    <line x1="0" y1="-280" x2="0" y2="280" stroke="{a}" stroke-opacity="0.6" stroke-width="6"/>
    <text y="60" text-anchor="middle" font-family="{FONT}" font-size="170" font-weight="bold" letter-spacing="10" fill="{g}">B3</text>
  </g>''')
    return "\n".join(parts)


ZONES = {
    "steel-order": (steel_order, "#191c20", "#0b0d0f", "CHAPTER VII · FIELD SECTOR 04", "PLATE 0451-SO"),
    "desert-republic": (desert_republic, "#2a2318", "#120f0a", "RANGER POST 12 · EASTERN LINE", "BANNER 0207-DR"),
    "bronze-legion": (bronze_legion, "#2a100e", "#120605", "LEGIO XVII · CASTRA ORIENS", "STANDARD 0117-BL"),
    "shadow-directorate": (shadow_directorate, "#0c1016", "#050709", "CONTINUITY OF COMMAND · SITE 9", "FILE 0009-SD"),
    "harbor-militia": (harbor_militia, "#111826", "#080b12", "MUSTER FREQ 101.7 · ALL SETTLEMENTS", "SIGNAL 1017-HM"),
    "clean-room": (clean_room, "#0a1412", "#040908", "SUBLEVEL B3 · STERILE ZONE", "SEAL 0003-CR"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "backgrounds"))
    ap.add_argument("--svg-only", action="store_true")
    args = ap.parse_args()
    auras = read_auras(os.path.join(ROOT, "extras", "auras.conf"))
    os.makedirs(args.out, exist_ok=True)
    for n, name in enumerate(ORDER, 1):
        draw, top, bottom, subtitle, serial = ZONES[name]
        c = auras[name]
        svg = frame(top, bottom, c, draw(c), c["label"].upper(), subtitle, serial)
        stem = os.path.join(args.out, f"zone-{n}-{name}")
        if args.svg_only:
            with open(stem + ".svg", "w", encoding="utf-8") as f:
                f.write(svg)
        else:
            subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-o", stem + ".png"],
                           input=svg.encode(), check=True)
        print(stem + (".svg" if args.svg_only else ".png"))
        # Menu-button trefoil in this aura's accent (wasteland.menubutton).
        trefoil = os.path.join(ROOT, "extras", "assets", f"trefoil-{name}.svg")
        with open(trefoil, "w", encoding="utf-8") as f:
            f.write(TREFOIL.format(color=c["accent"], label=c["label"]))
        print(trefoil)
    return 0


# Radiation trefoil (standard 1 : 1.5 : 5 proportions), as extras/assets/trefoil.svg.
TREFOIL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-5.2 -5.2 10.4 10.4" width="512" height="512">
  <!-- Radiation trefoil, {label} aura accent. Made by tools/make-zone-wallpapers.py -->
  <circle cx="0" cy="0" r="1" fill="{color}"/>
  <path d="M-2.5000,4.3301 A5,5 0 0 0 2.5000,4.3301 L0.7500,1.2990 A1.5,1.5 0 0 1 -0.7500,1.2990 Z M5.0000,-0.0000 A5,5 0 0 0 2.5000,-4.3301 L0.7500,-1.2990 A1.5,1.5 0 0 1 1.5000,-0.0000 Z M-2.5000,-4.3301 A5,5 0 0 0 -5.0000,-0.0000 L-1.5000,-0.0000 A1.5,1.5 0 0 1 -0.7500,-1.2990 Z" fill="{color}"/>
</svg>
"""


if __name__ == "__main__":
    sys.exit(main())
