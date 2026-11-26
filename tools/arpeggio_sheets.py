"""Sheets: 4-note arpeggios (maj7, 7, m7, m7♭5, °7) in C, bass or guitar, starting on the lowest string.

Shapes are computed in arpeggio_shapes.py; this file only draws them.
Readable in black and white: each degree has its own marker and grey level.
Usage: python3 arpeggio_sheets.py bass|guitar <output.pdf>
       python3 arpeggio_sheets.py bass|guitar --check   (list the selected shapes)
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

from arpeggio_shapes import CHORDS, PENTA, Inst, degree_of_pitch, shapes, func

STYLE = {
    "1": dict(marker="o", face="#000000", text="white"),
    "3": dict(marker="o", face="#2e86c1", text="white"),
    "5": dict(marker="o", face="#f7dc6f", text="black"),
    "7": dict(marker="s", face="#ffffff", text="black"),
}


# ---------------------------------------------------------------- drawing

def draw_style_note(ax, x, y, d, ms):
    st = STYLE[func(d)]
    ax.plot(x, y, st["marker"], ms=ms if st["marker"] == "o" else ms - 2,
            mfc=st["face"], mec="black", mew=1.2, zorder=3)
    ax.text(x, y, d, ha="center", va="center", fontsize=(6.5 if len(d) > 2 else 7.5) * ms / 15,
            color=st["text"], weight="bold", zorder=4)


def draw_frame(ax, inst, lo, hi, fs=7):
    top = inst.n - 1
    for i in range(inst.n):
        ax.plot([lo - 0.5, hi + 0.5], [i, i], color="#444", lw=0.6 + 0.35 * (top - i), zorder=1)
    for f in range(max(lo, 1), hi + 1):
        ax.plot([f + 0.5, f + 0.5], [0, top], color="#888", lw=0.9, zorder=1)
        ax.text(f, -0.8, str(f), ha="center", va="center", fontsize=fs, color="#555")
    if lo <= 0:
        ax.plot([0.5, 0.5], [0, top], color="#000", lw=4, zorder=1)
    else:
        ax.plot([lo - 0.5, lo - 0.5], [0, top], color="#888", lw=0.9, zorder=1)
    for i, s in enumerate(inst.labels):
        ax.text(lo - 1.0, i, s, ha="center", va="center", fontsize=8.5, weight="bold")


def draw_penta(ax, inst, lo, hi, penta, played, ms):
    """Faint pentatonic under the arpeggio: a pale grey halo wider than the arpeggio notes;
    pentatonic notes that are not played (not in `played`, a set of (string, fret)) show their
    degree in grey."""
    for i in range(inst.n):
        for f in range(lo, hi + 1):
            d = degree_of_pitch(inst.midi[i] + f, penta)
            if d:
                ax.plot(f, i, "o", ms=ms * 1.5, mfc="#e6e6e6", mec="#bdbdbd", mew=0.8, zorder=2)
                if (i, f) not in played:
                    ax.text(f, i, d, ha="center", va="center", fontsize=7 * ms / 15,
                            color="#999999", zorder=2)


def draw_position(ax, inst, sh, extras=()):
    p = sh.pos
    lo, hi = max(p - 1, 0), p + 4
    top = inst.n - 1
    ms = 15 if inst.n == 4 else 12
    draw_frame(ax, inst, lo, hi)
    ax.add_patch(Rectangle((p - 0.5, -0.35), 4, top + 0.7, color="#ececec", zorder=0))
    draw_penta(ax, inst, lo, hi, extras, {(i, f) for i, f, _, _ in sh.notes}, ms)
    for i, f, d, ext in sh.notes:
        draw_style_note(ax, f, i, d, ms)
        if ext and i < inst.n - 1:
            alt = f - inst.gap(i)  # same note on the next string
            ax.plot(alt, i + 1, "o", ms=ms, mfc="white", mec="#777", mew=1, zorder=3)
            ax.text(alt, i + 1, f"({d})", ha="center", va="center", fontsize=5.5, zorder=4)
    ax.set_xlim(lo - 1.4, hi + 0.7)
    ax.set_ylim(-1.2, top + 0.6)
    ax.axis("off")


def draw_full_neck(ax, inst, degrees, extras=(), penta_txt="", last=20):
    top = inst.n - 1
    draw_frame(ax, inst, 0, last)
    for f in (3, 5, 7, 9, 15, 17, 19):
        ax.plot(f, top / 2, "o", color="#e5e5e5", ms=6, zorder=0)
    ax.plot([12, 12], [top / 2 - 1, top / 2 + 1], "o", color="#e5e5e5", ms=6, ls="none", zorder=0)
    played = {(i, f) for i in range(inst.n) for f in range(last + 1) if degree_of_pitch(inst.midi[i] + f, degrees)}
    draw_penta(ax, inst, 0, last, extras, played, 13 if inst.n == 4 else 10)
    for i in range(inst.n):
        for f in range(0, last + 1):
            d = degree_of_pitch(inst.midi[i] + f, degrees)
            if d:
                draw_style_note(ax, f, i, d, 13 if inst.n == 4 else 10)
    ax.set_xlim(-1.4, last + 0.7)
    ax.set_ylim(-1.2, top + 0.6)
    ax.set_title(f"Overview: every arpeggio note on the neck (frets 0 to {last}){penta_txt}", fontsize=9, loc="left")
    ax.axis("off")


def page(pdf, inst, name, desc, degrees, spelled):
    fig = plt.figure(figsize=(11.69, 8.27))  # A4 landscape
    fig.suptitle(f"{name} — {desc}     ({spelled})     · {inst.name}", fontsize=15, weight="bold",
                 x=0.04, ha="left", y=0.975)
    six = inst.n == 6
    neck_h = 0.13 if six else 0.11
    neck_y = 0.92 - neck_h
    penta_name, extras = PENTA.get(name, ("", []))
    penta_txt = f" · pale grey: {penta_name}" if penta_name else ""
    draw_full_neck(fig.add_axes([0.04, neck_y, 0.94, neck_h]), inst, degrees, extras, penta_txt)

    ss = shapes(inst, degrees)
    top, bottom = neck_y - 0.02, 0.01
    cell = (top - bottom) / 4  # fixed height: same grid size on every page
    h = cell - 0.01
    for k, sh in enumerate(ss):
        r, c = divmod(k, 2)
        y = top - (r + 1) * cell
        draw_position(fig.add_axes([0.02 + 0.49 * c, y, 0.47, h]), inst, sh, extras)
    pdf.savefig(fig)
    plt.close(fig)


def check(inst):
    for name, _, degrees, _ in CHORDS:
        for sh in shapes(inst, degrees):
            print(f"{name:6} fret {sh.pos:2}  start {sh.start:3}  finger {sh.finger}  "
                  f"{sh.side:6}  {sh.n_stretch} stretch")


def main():
    inst = Inst(sys.argv[1])
    if sys.argv[2] == "--check":
        check(inst)
        return
    with PdfPages(sys.argv[2]) as pdf:
        for name, desc, degrees, spelled in CHORDS:
            page(pdf, inst, name, desc, degrees, spelled)


if __name__ == "__main__":
    main()
