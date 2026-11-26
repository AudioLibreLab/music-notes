"""Fretboard figure as SVG: natural notes only (no sharps or flats), frets 0 to 12.

High e string on top, as in tablature. Half steps without a sharp in between (E-F, B-C)
are highlighted, since they are the landmarks that make the rest easy to find.
Usage: python3 fretboard_diagram.py <output.svg> [guitar|bass]
"""
import sys

NAMES = {0: "C", 2: "D", 4: "E", 5: "F", 7: "G", 9: "A", 11: "B"}
TUNINGS = {  # lowest to highest, as pitch classes
    "guitar": [("E", 4), ("A", 9), ("D", 2), ("G", 7), ("B", 11), ("e", 4)],
    "bass": [("E", 4), ("A", 9), ("D", 2), ("G", 7)],
}
FRETS = 12
FW, SH = 60, 34          # fret width, string spacing
X0, Y0 = 50, 30          # nut position, top string


def svg(kind):
    strings = list(reversed(TUNINGS[kind]))  # top = highest string
    n = len(strings)
    w = X0 + FW * FRETS + 30
    h = Y0 + SH * (n - 1) + 60
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
           f'font-family="system-ui, sans-serif" font-size="14">',
           f'<rect width="{w}" height="{h}" rx="8" fill="#ffffff"/>']
    yb = Y0 + SH * (n - 1)
    # fret inlays
    for f in (3, 5, 7, 9):
        out.append(f'<circle cx="{X0 + FW * (f - 0.5)}" cy="{(Y0 + yb) / 2}" r="7" fill="#e8e8e8"/>')
    for dy in (-SH, SH):
        out.append(f'<circle cx="{X0 + FW * 11.5}" cy="{(Y0 + yb) / 2 + dy}" r="7" fill="#e8e8e8"/>')
    # frets and nut
    for f in range(FRETS + 1):
        x = X0 + FW * f
        out.append(f'<line x1="{x}" y1="{Y0}" x2="{x}" y2="{yb}" stroke="{"#111" if f == 0 else "#999"}" '
                   f'stroke-width="{6 if f == 0 else 2}"/>')
        out.append(f'<text x="{x - FW / 2 if f else X0 - 28}" y="{yb + 34}" text-anchor="middle" '
                   f'fill="#777" font-size="12">{f if f else "open"}</text>')
    # strings
    for i in range(n):
        y = Y0 + SH * i
        out.append(f'<line x1="{X0 - 22}" y1="{y}" x2="{X0 + FW * FRETS}" y2="{y}" stroke="#555" '
                   f'stroke-width="{1 + 0.4 * i}"/>')
    # notes
    for i, (_, pc) in enumerate(strings):
        y = Y0 + SH * i
        for f in range(FRETS + 1):
            name = NAMES.get((pc + f) % 12)
            if not name:
                continue
            x = X0 - 28 if f == 0 else X0 + FW * (f - 0.5)
            landmark = name in ("E", "F", "B", "C")
            fill = "#2e86c1" if landmark else "#333333"
            out.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{fill}"/>')
            out.append(f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-weight="700" '
                       f'fill="#ffffff">{name}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    kind = sys.argv[2] if len(sys.argv) > 2 else "guitar"
    with open(sys.argv[1], "w", encoding="utf-8") as fh:
        fh.write(svg(kind))
