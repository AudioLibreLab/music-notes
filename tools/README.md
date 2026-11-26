# Tools

Generators for the figures and sheets of this repository.

## Scale diagrams

```sh
python3 scale_diagrams.py ../harmony/img   # SVG figures of the scales
```

## Arpeggio sheets

Generator for the arpeggio sheets in [guitar/](../guitar/arpeggios.md) and
[bass/](../bass/arpeggios.md). Needs Python 3 and matplotlib.

```sh
python3 test_arpeggio_shapes.py
python3 arpeggio_sheets.py guitar ../guitar/seventh-chord-arpeggios-guitar.pdf
python3 arpeggio_sheets.py bass ../bass/seventh-chord-arpeggios-bass.pdf
python3 arpeggio_sheets.py guitar --check   # list the selected shapes
```

`arpeggio_shapes.py` computes the shapes, `arpeggio_sheets.py` draws them.
The code in this folder is licensed under the GNU GPL v3 (see [LICENSE](LICENSE)).
