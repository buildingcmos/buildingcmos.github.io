"""Builds index.html for the cmos site from the page template.

Draws the brand graphics from the bin map kit's geometry and drops them into
the template, so the site stays one self-contained file:
  - the wafer icon and short lockup (exact geometry from the kit's SVGs)
  - the wafer map in the masthead (dies spelling cmos)
  - the die strip in the footer

Usage: python3 src/build.py src/index.src.html index.html [bin seed]
Needs Python 3 and nothing else.
"""
import math
import random
import sys
from urllib.parse import quote

# ---------------------------------------------------------------- logo
# geometry read off the kit's icon: 120 box, r 56 wafer with a flat,
# 13.1 dies on a 16.5 pitch, corner radius 0.9
DIE, PITCH, ORG, RX = 13.1, 16.5, 20.45, 0.9
INNER = DIE - 2 * RX  # 11.3


def n(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s


def die_hole(col, row):
    """A rounded die drawn counter-clockwise (a hole in the wafer)."""
    x = ORG + col * PITCH
    y = ORG + row * PITCH
    return (
        f"M{n(x + RX)},{n(y)}a{RX},{RX} 0 0 0 -{RX},{RX}v{n(INNER)}"
        f"a{RX},{RX} 0 0 0 {RX},{RX}h{n(INNER)}a{RX},{RX} 0 0 0 {RX},-{RX}"
        f"v-{n(INNER)}a{RX},{RX} 0 0 0 -{RX},-{RX}Z"
    )


def die_solid(col, row):
    x = ORG + col * PITCH
    y = ORG + row * PITCH
    return (
        f"M{n(x + RX)},{n(y)}h{n(INNER)}a{RX},{RX} 0 0 1 {RX},{RX}v{n(INNER)}"
        f"a{RX},{RX} 0 0 1 -{RX},{RX}h-{n(INNER)}a{RX},{RX} 0 0 1 -{RX},-{RX}"
        f"v-{n(INNER)}a{RX},{RX} 0 0 1 {RX},-{RX}Z"
    )


ICON_DIES = [(c, 0) for c in (1, 2, 3)] + [
    (c, r) for r in (1, 2, 3) for c in range(5)
] + [(c, 4) for c in (1, 2, 3)]
WAFER = "M33.401,109.28A56,56 0 1 1 86.599,109.28Z"
ICON_WAFER = WAFER + "".join(die_hole(c, r) for c, r in ICON_DIES)
BIN_DIES = [((3, 1), "#009BDF"), ((0, 2), "#ED037C"), ((2, 3), "#C0D028")]

# the name, as outlined in the kit's short lockup (martian mono 800)
WORDMARK = (
    "M173.23 81.68Q166.42 81.68 161.39 78.72Q156.36 75.76 153.62 70.32Q150.88 64.88 150.88 57.48"
    "Q150.88 49.93 153.66 44.38Q156.43 38.83 161.5 35.84Q166.57 32.84 173.45 32.84"
    "Q179.74 32.84 184.37 35.39Q188.99 37.95 191.62 42.57Q194.25 47.2 194.47 53.56H182.63"
    "Q181.67 49.27 179.3 46.9Q176.93 44.53 173.45 44.53Q168.87 44.53 166.28 47.94"
    "Q163.69 51.34 163.69 57.48Q163.69 63.4 166.2 66.7Q168.72 69.99 173.16 69.99"
    "Q176.27 69.99 178.45 68.06Q180.63 66.14 181.67 62.59H193.66Q193.14 68.43 190.47 72.73"
    "Q187.81 77.02 183.41 79.35Q179 81.68 173.23 81.68Z"
    "M199.06 34.32H211.71V39.5H214.3Q214.82 37.06 216 35.5Q217.93 32.84 221.48 32.84"
    "Q224.81 32.84 226.66 35.43Q227.77 37.06 228.29 39.5H230.8Q231.32 37.06 232.51 35.5"
    "Q234.5 32.84 238.13 32.84Q241.76 32.84 243.64 35.95Q245.53 39.06 245.53 44.98V80.2H233.91"
    "V50.01Q233.91 48.23 233.17 47.31Q232.43 46.38 231.03 46.38Q229.62 46.38 228.88 47.31"
    "Q228.14 48.23 228.14 50.01V80.2H216.52V50.01Q216.52 48.23 215.75 47.31Q214.97 46.38 213.64 46.38"
    "Q212.23 46.38 211.49 47.31Q210.75 48.23 210.75 50.01V80.2H199.06V34.32Z"
    "M272.54 81.68Q265.73 81.68 260.7 78.72Q255.67 75.76 252.93 70.25Q250.19 64.73 250.19 57.26"
    "Q250.19 49.71 252.93 44.24Q255.67 38.76 260.7 35.8Q265.73 32.84 272.54 32.84"
    "Q279.42 32.84 284.42 35.8Q289.41 38.76 292.15 44.24Q294.89 49.71 294.89 57.26"
    "Q294.89 64.73 292.15 70.25Q289.41 75.76 284.42 78.72Q279.42 81.68 272.54 81.68Z"
    "M272.54 69.99Q277.13 69.99 279.61 66.62Q282.09 63.25 282.09 57.26Q282.09 51.27 279.61 47.9"
    "Q277.13 44.53 272.54 44.53Q268.03 44.53 265.51 47.9Q262.99 51.27 262.99 57.26"
    "Q262.99 63.25 265.51 66.62Q268.03 69.99 272.54 69.99Z"
    "M315.83 65.84Q316.79 68.06 318.79 69.28Q320.79 70.51 323.82 70.51Q327.23 70.51 328.96 69.58"
    "Q330.7 68.66 330.7 66.95Q330.7 65.33 329.56 64.51Q328.41 63.7 325.89 63.48L318.79 62.74"
    "Q311.02 61.92 307.13 58.41Q303.25 54.89 303.25 48.45Q303.25 41.2 308.54 37.02"
    "Q313.83 32.84 323.23 32.84Q333.29 32.84 338.62 37.02Q343.95 41.2 344.39 49.56H331.96"
    "Q331.22 46.83 329.04 45.42Q326.86 44.01 323.23 44.01Q319.68 44.01 317.83 44.98"
    "Q315.98 45.94 315.98 47.71Q315.98 49.27 317.12 50.08Q318.27 50.9 320.79 51.19L327.82 51.86"
    "Q335.74 52.67 339.55 56.15Q343.36 59.63 343.36 66.07Q343.36 70.95 341.06 74.47"
    "Q338.77 77.98 334.4 79.83Q330.04 81.68 323.82 81.68Q314.28 81.68 309.1 77.68"
    "Q303.92 73.69 303.25 65.84H315.83Z"
)


def lockup_symbols():
    bins = "".join(f'<path d="{die_solid(c, r)}" fill="{col}"/>' for (c, r), col in BIN_DIES)
    icon = f'<path fill-rule="evenodd" fill="currentColor" d="{ICON_WAFER}"/>{bins}'
    return (
        f'<symbol id="lockup" viewBox="0 0 348.76 120">{icon}'
        f'<path fill="currentColor" d="{WORDMARK}"/></symbol>'
    )


def favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">'
        '<path fill="#00458C" d="M31.424,108.16A56,56 0 1 1 88.576,108.16Z"/>'
        '<path fill="#009BDF" d="M76.5,21.5h17a2,2 0 0 1 2,2v17a2,2 0 0 1 -2,2h-17a2,2 0 0 1 -2,-2v-17a2,2 0 0 1 2,-2Z"/>'
        '<path fill="#ED037C" d="M26.5,46.5h17a2,2 0 0 1 2,2v17a2,2 0 0 1 -2,2h-17a2,2 0 0 1 -2,-2v-17a2,2 0 0 1 2,-2Z"/>'
        '<path fill="#C0D028" d="M51.5,71.5h17a2,2 0 0 1 2,2v17a2,2 0 0 1 -2,2h-17a2,2 0 0 1 -2,-2v-17a2,2 0 0 1 2,-2Z"/>'
        "</svg>"
    )
    return quote(svg, safe="/:=,'")


# ---------------------------------------------------------------- wafer map
# 24 rows on a pitch of 10, dies 8.6 tall, so the gaps between them read as a grid
# (O is the gap on each side of a die). the letters are one die thick. there is at least
# one whole die of wafer between the word and the edge all the way round. the flat sits
# at 92% of the radius, which leaves 23 rows of dies: an odd count, so the 5-row word
# sits exactly in the middle.
N, P, D = 24, 10, 8.6
O = (P - D) / 2
R = N * P / 2
# dies are wider than they are tall, like most real dies: 21 columns across the same
# 240 wide wafer (a pitch of about 11.4). the gap between columns is a thin 0.8 so the
# dies read wide; the 1.4 gap between rows keeps them reading as rows
NC = 21
PX = N * P / NC
DX = PX - 0.8
OX = (PX - DX) / 2
FLAT = R + 0.92 * R

GLYPHS = {
    "c": ["XXX", "X..", "X..", "X..", "XXX"],
    "m": ["XXXXX", "X.X.X", "X.X.X", "X.X.X", "X.X.X"],
    "o": ["XXX", "X.X", "X.X", "X.X", "XXX"],
    "s": ["XXX", "X..", "XXX", "..X", "XXX"],
}
WORD, GAP, ROW0 = "cmos", 1, 9


def on_wafer(c, r):
    x0, y0 = c * PX + OX, r * P + O
    x1, y1 = x0 + DX, y0 + D
    if y1 > FLAT:
        return False
    return all((x - R) ** 2 + (y - R) ** 2 <= (R - 0.5) ** 2 for x in (x0, x1) for y in (y0, y1))


def runs(cols):
    """Consecutive columns -> (first, last) pairs."""
    out, cols = [], sorted(cols)
    for c in cols:
        if out and c == out[-1][1] + 1:
            out[-1][1] = c
        else:
            out.append([c, c])
    return out


def row_path(cols_by_row):
    parts = []
    for r in sorted(cols_by_row):
        for a, b in runs(cols_by_row[r]):
            parts.append(f"M{n(a * P + O)} {n(r * P + P / 2)}h{n((b - a) * P + D)}")
    return "".join(parts)


def wafer_map(seed):
    dies = {(c, r) for c in range(NC) for r in range(N) if on_wafer(c, r)}
    width = sum(len(GLYPHS[ch][0]) for ch in WORD) + GAP * (len(WORD) - 1)
    col0 = (NC - width) // 2
    passed, c = set(), col0
    for ch in WORD:
        g = GLYPHS[ch]
        for r, line in enumerate(g):
            for i, px in enumerate(line):
                if px == "X":
                    passed.add((c + i, ROW0 + r))
        c += len(g[0]) + GAP
    assert passed <= dies, "the word runs off the wafer"
    rows = range(ROW0, ROW0 + len(GLYPHS[WORD[0]]))
    assert all((col0 - 1, r) in dies and (col0 + width, r) in dies for r in rows), "the word touches the edge"

    # 9 binned dies: inside the edge, clear of the word, never touching
    rng = random.Random(seed)
    # nothing binned inside the word's own block, so the letters stay clean
    near_word = {(c, r) for c in range(col0 - 1, col0 + width + 1) for r in range(ROW0 - 1, ROW0 + len(GLYPHS[WORD[0]]) + 1)}
    inner = [d for d in sorted(dies) if all((d[0] + dc, d[1] + dr) in dies for dc in (-1, 0, 1) for dr in (-1, 0, 1))]
    rng.shuffle(inner)
    bins = []
    for d in inner:
        if d in near_word:
            continue
        if any(max(abs(d[0] - b[0]), abs(d[1] - b[1])) < 3 for b in bins):
            continue
        bins.append(d)
        if len(bins) == 9:
            break
    assert len(bins) == 9
    bins.sort(key=lambda d: (d[1], d[0]))  # probe order: row by row

    # every die is its own rect, so each one can answer the pointer on its own
    plain = dies - passed - set(bins)
    cells = "".join(
        f'<rect class="{cls}" x="{n(c * PX + OX)}" y="{n(r * P + O)}" width="{n(DX)}" height="{n(D)}"/>'
        for cls, group in (("plain", plain), ("pass", passed))
        for c, r in sorted(group, key=lambda d: (d[1], d[0]))
    )
    rects = "".join(
        f'<rect class="b{i % 3 + 1}" style="--i:{i}" x="{n(c * PX + OX)}" y="{n(r * P + O)}" width="{n(DX)}" height="{n(D)}"/>'
        for i, (c, r) in enumerate(bins)
    )
    rr = R + 8
    fy = FLAT + 6
    half = math.sqrt(rr * rr - (fy - R) ** 2)
    edge = f"M{n(R - half)} {n(fy)}A{n(rr)} {n(rr)} 0 1 1 {n(R + half)} {n(fy)}Z"
    svg = (
        f'<svg viewBox="{n(R - rr - 2)} {n(R - rr - 2)} {n(2 * rr + 4)} {n(fy - (R - rr) + 4)}" role="img" '
        'aria-label="A wafer map: dies arranged in a circle with a flat at the bottom. The dark blue dies spell CMOS, '
        'and a few blue, magenta and lime dies are scattered around.">'
        f'<path class="edge" d="{edge}"/>'
        f"{cells}{rects}</svg>"
    )
    return svg, len(dies), len(passed), len(bins)


# ---------------------------------------------------------------- die strip
def strip(seed, count=300, die=13, gap=3, every=(2, 5)):
    """One row of dies. bins come every 2 to 5 dies by default, so the row is busy with color, and never touch."""
    rng = random.Random(seed)
    pitch = die + gap
    bins, i = [], rng.randint(1, 3)
    while i < count - 2:
        bins.append(i)
        i += rng.randint(*every)
    segs, start = [], 0
    for b in bins + [count]:
        if b > start:
            segs.append(f"M{start * pitch} {die / 2:g}h{(b - start - 1) * pitch + die}")
        start = b + 1
    rects = "".join(
        f'<rect class="b{rng.randint(1, 3)}" x="{b * pitch}" width="{die}" height="{die}"/>' for b in bins
    )
    w = count * pitch
    return (
        f'<svg width="{w}" height="{die}" viewBox="0 0 {w} {die}" aria-hidden="true" focusable="false">'
        f'<path d="{"".join(segs)}"/>{rects}</svg>'
    )


def main(src, out):
    html = open(src, encoding="utf-8").read()
    wafer, total, passed, binned = wafer_map(seed=int(sys.argv[3]) if len(sys.argv) > 3 else 6)
    parts = {
        "{{FAVICON}}": favicon(),
        "{{SYMBOLS}}": lockup_symbols(),
        "{{WAFER}}": wafer,
        "{{STRIP_B}}": strip(seed=11),
    }
    for k, v in parts.items():
        assert k in html, k
        html = html.replace(k, v)
    assert "{{" not in html, "unfilled placeholder"
    open(out, "w", encoding="utf-8").write(html)
    print(f"{out}: {len(html.encode()):,} bytes; wafer {total} dies, {passed} pass, {binned} binned")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
