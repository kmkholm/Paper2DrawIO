# Paper2DrawIO v3

**Journal-grade, fully editable draw.io figures for research papers in any field, designed from the paper itself.**

A [Claude Skill](https://docs.claude.com) and a one-file Python library. It reads the method of a
paper, works out a design for that paper (composition, containers, colour, type, data marks),
draws the figure as an editable `.drawio` file, checks it against the figure rules of the target
journal, and exports PDF, PNG and TIFF.

<p align="center"><img src="assets/gallery.png" width="860" alt="Figures drawn by the examples"></p>

The figures above come from the scripts in `examples/`. Three are textbook network architectures
(the Transformer with its layers, LeNet-5 drawn to scale, an LSTM cell); the other eight are
invented studies. The point is the range: a water balance drawn as flow bands, a process flow
diagram, a dam section to scale, an optical bench, a stepped-wedge trial design, a logic model, a
signalling pathway and the events of a trial, each in the manner of its field.

## What changed since v2

| v2 | v3 |
|---|---|
| one look (stage bands) | no fixed look: every design dimension is chosen per paper |
| deep-learning architectures | any field: engineering, medicine, social science, linguistics, environment, reviews |
| manual sizing | journal presets (Nature, Science, Cell Press, IEEE, Elsevier, Springer, Wiley, PLOS, MDPI, ACM, Frontiers, Taylor & Francis, LNCS, thesis) |
| no checks | a linter that judges the figure at its printed size |
| drawn glyphs | 398 vector icons from the draw.io stencil libraries, and real data marks |
| figures looked alike | a look history that keeps two papers from sharing one look |

## How it works

1. **Read the paper**: the parts of the method, what is new, the real material (shapes, counts,
   samples, equations), the journal and the column width.
2. **Take the conventions of the field** (`references/fields.md`) and the rules of the journal
   (`references/journals.md`).
3. **Decide the design**: `propose` derives three different sets of choices from the words of the
   paper, the venue and the looks used before; one is taken, mixed or replaced by a design of
   one's own.
4. **Write a generator script** with `p2d.py`, using the real data of the paper.
5. **Render, look, lint, repair** until the report is clean and the picture is right.
6. **Deliver** `Figure1.drawio`, `Figure1.pdf`, `Figure1.png` or `.tiff`, and the script.

The design space: 17 compositions, 18 container treatments, 19 palettes (or any list of colours),
7 type pairs (or any pair), corners, connectors and panel letters, all independent of each other,
plus `container()` and `raw()` for anything that is in none of the lists.

## Installation

**Claude apps.** Download `paper2drawio.skill` from this repository and add it as a skill.

**Claude Code and other agents.** Copy the folder (`SKILL.md`, `scripts/`, `references/`,
`examples/`, `assets/`) to your skills directory, for example `~/.claude/skills/paper2drawio/`.

Requirements: Python 3.8 or later; [draw.io desktop](https://github.com/jgraph/drawio-desktop/releases)
for the exports; Pillow is optional (pictures, heat-maps, exact text widths).

## Use

```
[attach the paper]
Draw Figure 1 for this paper. Target journal: IEEE Transactions on Industrial Informatics, double column.
```

```
ارسم شكل المنهجية لهذه الورقة لمجلة Scientific Reports
```

```
Redraw this screenshot as an editable draw.io figure at Elsevier single-column width.
```

## The library on its own

```python
from p2d import Fig, m

f = Fig(journal='springer', width='double', H=520,
        layout='tiers', panel='side', palette='forest', font='sans', r=6)

with f.panel(14, 14, f.W - 28, 150, 'Field', hue=0) as p:
    probe = f.picture_box(p.inner.x, p.inner.y + 10, 170, 96, 'Soil probe', icon='transducer', side='top')
    trace = f.tile(p.inner.x + 230, p.inner.y + 6, 240, 100, hue=1, label='moisture, 15-min readings')
    f.curve(trace.x + 8, trace.y + 8, 224, 84, readings, color=f.hue(1).base)
    f.link(probe, trace)

f.save('out/Figure1', formats=('pdf', 'png', 'tiff'), dpi=600)   # prints the size line and the lint report
```

```
python scripts/p2d.py propose "<paper title>" "<field>" "<journal or publisher>" "<words on the method>"
python scripts/p2d.py lint Figure1.drawio 180 elsevier
python scripts/p2d.py layouts | palettes | journals | icons | api | history
```

## Repository

```
SKILL.md                    the workflow and the rules
scripts/p2d.py              the library and the command line (standard library only)
references/design-space.md  every design dimension and when each option suits
references/fields.md        figure conventions by field
references/journals.md      figure specifications of the large publishers, with sources
references/api.md           every call with its arguments
references/icons.md         the built-in icon names
examples/                   eleven generators: three network architectures, eight invented studies
assets/                     gallery, icon sheet, palette sheet
paper2drawio.skill          the packaged skill
```

## Licence

MIT.

## Author

**Dr. Mohammed Tawfik**, Assistant Professor and Head of the Department of Cyber Security and
Cloud Computing, Ajloun National University, Jordan.
[GitHub @kmkholm](https://github.com/kmkholm) · ORCID [0000-0002-1227-387X](https://orcid.org/0000-0002-1227-387X)
