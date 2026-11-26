"""Shapes of 4-note arpeggios (maj7, 7, m7, m7♭5, °7) in C, for bass or guitar.

Each shape starts on the lowest string. For each position p (first finger on fret p,
p = 1 to 12: one octave, as low as possible on the neck), the hand covers frets p..p+3; a note
on fret p+4 (gap between two strings tuned a fourth apart) is a stretch. The starting note is
the lowest arpeggio note on the lowest string in that zone. Left side: start under finger 1
or 2; right side: finger 3 or 4.

Shapes with 2 stretches or more are dropped; for a given (start degree, side) the shape with
the fewest stretches is kept (on a tie: left → finger 2 if the third is major, 1 if minor;
right → finger 4). The result is sorted by position.

No drawing here: see arpeggio_sheets.py for the PDF sheets.
"""
from dataclasses import dataclass

INSTRUMENTS = {
    # (display name, [(label, open-string MIDI note)] from lowest to highest)
    "bass": ("bass", [("E", 28), ("A", 33), ("D", 38), ("G", 43)]),
    "guitar": ("guitar", [("E", 40), ("A", 45), ("D", 50), ("G", 55), ("B", 59), ("e", 64)]),
}
ROOT_PC = 0  # C

CHORDS = [
    ("CΔ7", "major 7", [("1", 0), ("3", 4), ("5", 7), ("7", 11)], "C  E  G  B"),
    ("C7", "dominant 7", [("1", 0), ("3", 4), ("5", 7), ("♭7", 10)], "C  E  G  B♭"),
    ("Cm7", "minor 7", [("1", 0), ("♭3", 3), ("5", 7), ("♭7", 10)], "C  E♭  G  B♭"),
    ("Cm7♭5", "half-diminished (ø)", [("1", 0), ("♭3", 3), ("♭5", 6), ("♭7", 10)], "C  E♭  G♭  B♭"),
    ("C°7", "diminished 7", [("1", 0), ("♭3", 3), ("♭5", 6), ("♭♭7", 9)], "C  E♭  G♭  B♭♭ (= A)"),
]

# Pentatonic drawn faintly under the arpeggio: (name, pentatonic degrees)
_PENTA_MAJ = [("1", 0), ("2", 2), ("3", 4), ("5", 7), ("6", 9)]
_PENTA_MIN = [("1", 0), ("♭3", 3), ("4", 5), ("5", 7), ("♭7", 10)]
PENTA = {
    "CΔ7": ("C major pentatonic", _PENTA_MAJ),
    "C7": ("C major pentatonic", _PENTA_MAJ),
    "Cm7": ("C minor pentatonic", _PENTA_MIN),
}

POSITIONS = range(1, 13)
MAX_STRETCH = 1


class Inst:
    def __init__(self, key):
        self.name, strings = INSTRUMENTS[key]
        self.labels = [s for s, _ in strings]
        self.midi = [m for _, m in strings]
        self.n = len(strings)

    def gap(self, i):
        """Interval (semitones) between string i and the next one."""
        return self.midi[i + 1] - self.midi[i]


def degree_of_pitch(midi, degrees):
    semis = (midi - ROOT_PC) % 12
    for d, s in degrees:
        if s == semis:
            return d
    return None


def func(d):
    """Function of a degree: '♭3' -> '3'."""
    return d[-1]


def position_notes(inst, p, degrees):
    """Arpeggio notes for position p (first finger on fret p, frets p..p+3).

    Between two strings a fourth apart, fret p+4 is taken as a stretch. Between G and B
    (major third, guitar) there is no gap. Returns a list (string, fret, degree, stretch)
    sorted by pitch.
    """
    notes = []
    for i in range(inst.n):
        frets = list(range(p, p + 4))
        if i < inst.n - 1 and inst.gap(i) == 5:
            frets.append(p + 4)
        for f in frets:
            if f < 0:
                continue
            d = degree_of_pitch(inst.midi[i] + f, degrees)
            if d:
                notes.append((i, f, d, f == p + 4))
    notes.sort(key=lambda n: inst.midi[n[0]] + n[1])
    return notes


@dataclass
class Shape:
    pos: int        # fret of the first finger
    start: str      # degree of the starting note (lowest string)
    finger: int     # finger on the starting note
    side: str       # "left" (finger 1 or 2) or "right" (finger 3 or 4)
    notes: list     # output of position_notes
    n_stretch: int  # number of stretches


def shape_at(inst, p, degrees):
    notes = position_notes(inst, p, degrees)
    _, f, d, _ = next(n for n in notes if n[0] == 0)
    finger = f - p + 1
    return Shape(p, d, finger, "left" if finger <= 2 else "right", notes,
                 sum(1 for n in notes if n[3]))


def shapes(inst, degrees):
    major = dict((func(d), s) for d, s in degrees)["3"] == 4
    pref = {"left": 2 if major else 1, "right": 4}
    best = {}
    for p in POSITIONS:
        sh = shape_at(inst, p, degrees)
        if sh.n_stretch > MAX_STRETCH:
            continue
        key = (sh.start, sh.side)
        rank = (sh.n_stretch, sh.finger != pref[sh.side])
        if key not in best or rank < best[key][0]:
            best[key] = (rank, sh)
    return sorted((sh for _, sh in best.values()), key=lambda sh: sh.pos)
