"""Tests for the arpeggio shapes. Usage: python3 test_arpeggio_shapes.py"""
from arpeggio_shapes import Inst, CHORDS, shapes


def counts(k):
    return [len(shapes(Inst(k), c[2])) for c in CHORDS]


assert counts("guitar") == [5, 5, 5, 5, 4], counts("guitar")
assert counts("bass") == [7, 6, 5, 6, 8], counts("bass")
s = shapes(Inst("guitar"), CHORDS[0][2])
assert [(x.pos, x.start, x.finger, x.n_stretch) for x in s] == \
    [(2, "5", 2, 0), (5, "7", 3, 1), (7, "7", 1, 0), (9, "3", 4, 1), (12, "3", 1, 0)], s
for k in ("bass", "guitar"):
    for c in CHORDS:
        ss = shapes(Inst(k), c[2])
        assert all(x.side == ("left" if x.finger <= 2 else "right") for x in ss)
        assert [x.pos for x in ss] == sorted(x.pos for x in ss)
        assert all(x.n_stretch <= 1 for x in ss)
        assert len({(x.start, x.side) for x in ss}) == len(ss)
print("OK")
