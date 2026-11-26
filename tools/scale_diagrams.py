"""Scale diagrams as SVG: the 12 semitones on a line, scale notes as filled dots.

Each gap between two scale notes is drawn with its real width, labelled W (whole step),
H (half step) or W+H (one and a half steps), so step sizes can be seen at a glance.
Usage: python3 scale_diagrams.py <output_dir>
"""
import sys
from pathlib import Path

CHROMA_SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
CHROMA_FLAT = ["C", "D♭", "D", "E♭", "E", "F", "G♭", "G", "A♭", "A", "B♭", "B"]

# name -> (root pitch class, semitones from root, degree labels, use flats)
SCALES = {
    "major-scale-c": (0, [0, 2, 4, 5, 7, 9, 11, 12], "1 2 3 4 5 6 7 8", False),
    "major-scale-f": (5, [0, 2, 4, 5, 7, 9, 11, 12], "1 2 3 4 5 6 7 8", True),
    "major-scale-g": (7, [0, 2, 4, 5, 7, 9, 11, 12], "1 2 3 4 5 6 7 8", False),
    "natural-minor-a": (9, [0, 2, 3, 5, 7, 8, 10, 12], "1 2 ♭3 4 5 ♭6 ♭7 8", False),
    "harmonic-minor-a": (9, [0, 2, 3, 5, 7, 8, 11, 12], "1 2 ♭3 4 5 ♭6 7 8", False),
    "melodic-minor-a": (9, [0, 2, 3, 5, 7, 9, 11, 12], "1 2 ♭3 4 5 6 7 8", False),
    "melodic-minor-c": (0, [0, 2, 3, 5, 7, 9, 11, 12], "1 2 ♭3 4 5 6 7 8", True),
}

STEP = {1: "H", 2: "W", 3: "W+H"}
STEP_COLOR = {1: "#2e86c1", 2: "#7a7a7a", 3: "#c0392b"}

UNIT = 46       # px per semitone
X0, W, H = 30, 30 + 12 * 46 + 30, 150
Y_ARC, Y_LINE, Y_NOTE, Y_DEG = 52, 80, 112, 136


def svg(root, semis, degrees, flats):
    names = CHROMA_FLAT if flats else CHROMA_SHARP
    degs = degrees.split()
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
           f'font-family="system-ui, sans-serif" font-size="15">',
           f'<rect width="{W}" height="{H}" rx="8" fill="#ffffff"/>',
           f'<line x1="{X0}" y1="{Y_LINE}" x2="{X0 + 12 * UNIT}" y2="{Y_LINE}" '
           f'stroke="#bbbbbb" stroke-width="2"/>']
    # semitone ticks (notes not in the scale)
    for s in range(13):
        if s not in semis:
            x = X0 + s * UNIT
            out.append(f'<circle cx="{x}" cy="{Y_LINE}" r="5" fill="#ffffff" stroke="#bbbbbb" stroke-width="2"/>')
    # steps: arcs with labels
    for a, b in zip(semis, semis[1:]):
        d = b - a
        xa, xb = X0 + a * UNIT + 10, X0 + b * UNIT - 10
        mid = (xa + xb) / 2
        c = STEP_COLOR[d]
        out.append(f'<path d="M{xa},{Y_LINE - 8} Q{mid},{Y_ARC - 18} {xb},{Y_LINE - 8}" '
                   f'fill="none" stroke="{c}" stroke-width="2.5"/>')
        out.append(f'<text x="{mid}" y="{Y_ARC - 12}" text-anchor="middle" font-weight="700" '
                   f'fill="{c}">{STEP[d]}</text>')
    # scale notes
    for s, deg in zip(semis, degs):
        x = X0 + s * UNIT
        fill = "#111111" if deg in ("1", "8") else "#444444"
        out.append(f'<circle cx="{x}" cy="{Y_LINE}" r="10" fill="{fill}"/>')
        out.append(f'<text x="{x}" y="{Y_NOTE}" text-anchor="middle" font-weight="700" '
                   f'fill="#111111">{names[(root + s) % 12]}</text>')
        out.append(f'<text x="{x}" y="{Y_DEG}" text-anchor="middle" fill="#777777" '
                   f'font-size="13">{deg}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    outdir = Path(sys.argv[1])
    outdir.mkdir(parents=True, exist_ok=True)
    for name, (root, semis, degrees, flats) in SCALES.items():
        (outdir / f"{name}.svg").write_text(svg(root, semis, degrees, flats), encoding="utf-8")
        print(outdir / f"{name}.svg")


if __name__ == "__main__":
    main()
