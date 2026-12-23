---
name: paper2drawio
description: Design and draw publication-quality, fully editable draw.io (.drawio) figures for research papers, theses and proposals in any field - method and architecture figures, system and testbed diagrams, study and participant flows (CONSORT, PRISMA), conceptual and path models, taxonomies, control loops, process flows, timelines, multi-panel overviews, graphical abstracts. The design is worked out from the paper itself (field, journal, content) and never from a fixed template, so every paper gets its own look; the figure is sized and checked against the target journal's figure rules and exported to PDF, PNG and TIFF. Use whenever the user asks to draw, design, redraw, improve, restyle or convert a figure, diagram, framework, pipeline, workflow, flowchart, block diagram or Figure 1, to turn a screenshot or sketch into draw.io, or to check an existing .drawio figure, even if draw.io is not named. Also for - ارسم شكل، شكل المنهجية، شكل الورقة، مخطط، رسم توضيحي، حوّل الصورة إلى draw io، drawio, diagrams.net, architecture diagram, framework figure.
---

# Paper2DrawIO v3

Author: Dr. Mohammed Tawfik, Assistant Professor and Head of the Department of Cyber Security and
Cloud Computing, Ajloun National University, Jordan. E-mail kmkhol01@gmail.com, ORCID
0000-0002-1227-387X. Research area: artificial intelligence and cyber security.

This skill draws the figures of a scientific paper as editable draw.io files. It has one library,
`scripts/p2d.py`, and one principle: **the paper decides the design**. There is no house style. The
composition, the containers, the colours, the type and the marks are chosen for the paper in hand,
from its field, its journal and what it actually contains, and the result must not look like the
figure of the previous paper.

A reader should be able to tell from the figure alone which field the paper belongs to. A clinical
trial, a control loop, a survey model and a vision network do not share a layout in the journals
that publish them, and they must not share one here.

## What you need

- Python 3.8 or later. Pillow is optional (pictures, heat-maps, exact text widths).
- draw.io desktop for the exports. `p2d.py` finds it in the usual places; otherwise set the
  environment variable `DRAWIO` to the executable. Without it the `.drawio` file is still written.
- On Windows set `PYTHONIOENCODING=utf-8` when you run the scripts.

## Workflow

Work through these steps in order. Do not start drawing at step 1.

### 1. Read the paper

Read the method (and the abstract) and write down, from the text and not from memory:

- the parts of the method in the order in which the data or the participants pass through them;
- what is new, in one sentence. That part will get the most area and the strongest contrast;
- the real material that can be shown: sample images, tensor shapes, example sentences or log
  lines, signals, counts (n =), coefficients, equations, parameter values, class names;
- the target journal, the column width the figure must fit, and the field.

If something needed for the figure is not in the paper (a count, a shape, a value), leave it out or
ask. Never invent a number, a result or a class name to make the figure look complete.

### 2. See how the field draws this kind of figure

Read `references/fields.md` for the conventions of the field (a participant flow has side boxes of
exclusions; a path model has ellipses and coefficients; a block diagram has summing junctions).
When a browser or a search tool is available, open two or three recent open-access articles of the
target journal and look at their method figures: how dense they are, which type they use, how much
colour, whether panels are lettered. Take the conventions. Do not copy any single figure.

Read the entry of the journal in `references/journals.md` for widths, type sizes, line weights,
panel letters and file formats.

### 3. Decide the design

Run the proposer and the history:

```
python scripts/p2d.py propose "<paper title>" "<field>" "<journal or publisher>" "<words on the method>"
python scripts/p2d.py history
```

`propose` prints three different full sets of choices derived from the paper's own words, the
venue and the looks used recently. A journal it does not recognise falls back to the generic
preset; pass the publisher then (`ieee`, `elsevier`, `springer`, `mdpi`, `wiley`, `tandf` ...). They are starting points. Take one, mix two, change any single
choice, or leave the lists altogether (see "Freedom" below). Then write the brief before any
code:

```
Message      the one thing the reader must take from the figure
Reader       journal, field, printed width
New part     what gets the most area, and how it is set apart
Composition  which arrangement, and why this content calls for it
Containers   how the parts are held together (or that they are not boxed at all)
Colour       palette, and what each hue means in this figure
Type         faces and sizes at print
Marks        which real data are drawn, and where
Not like     how it differs from the last figures in the history
```

Questions that settle most designs:

- What kind of thing is shown? A computation on data: show the data changing shape. A system of
  machines: show the machines and what travels between them. A procedure over people or samples:
  a flow with the counts. A theory: constructs and paths. A classification: a tree or a matrix.
  A physical set-up: the object in the middle with call-outs. A schedule: a time axis.
- How many parts? Three to six in a row read well; more need two rows, tiers, or an overview strip
  with enlarged panels.
- Does the figure need containers at all? Many good figures have none.
- Is colour carrying meaning? If it only decorates, use one accent on black line work.

### 4. Write the generator script

Put the script next to the paper (for example `figure_src/make_figure1.py`) and copy `p2d.py`
beside it, so the figure can be rebuilt later without this skill.

```python
from p2d import Fig, m

f = Fig(journal='springer', width='double', H=520,
        layout='tiers', panel='side', palette='forest', font='sans', r=6,
        arrow='#2f3e46', arrow_w=1.6, end='block')

with f.panel(14, 14, f.W - 28, 150, 'Field', hue=0) as p:
    probe = f.picture_box(p.inner.x, p.inner.y + 10, 170, 96, 'Soil probe', icon='transducer', side='top')
    trace = f.tile(p.inner.x + 230, p.inner.y + 6, 240, 100, hue=1, label='moisture, 15-min readings')
    f.curve(trace.x + 8, trace.y + 8, 224, 84, readings, color=f.hue(1).base)   # readings: real values
    f.link(probe, trace)

f.save('out/Figure1', formats=('pdf', 'png', 'tiff'), dpi=600)
```

How the canvas works: the width follows from the journal and the column (`width='single'`,
`'onehalf'`, `'double'` or a number of millimetres) at 6.667 px per printed millimetre, so 1200 px
is 180 mm. Sizes are canvas pixels; `f.pt(8)` is the pixel size that prints at 8 pt, and the
default label, title and small sizes (`f.fs`, `f.fs_t`, `f.fs_s`) already follow the journal preset.
Drawing calls return a `Box` (`x y w h r b cx cy`, anchors `left right top bottom`, `at(fx, fy)`,
`cols(n)`, `rows(n)`), which you pass to `link`, `join`, `note` and `dim`. Parts drawn inside
`with f.panel(...)` belong to that panel and move with it in draw.io, and so does a connector
whose points all lie inside it.

How much fits: a character takes about half the type size, so roughly 9 px at 7.5 pt and 10 px at
8.5 pt. A 180 mm figure (1200 px) holds about 120 characters across, a single column about 55.
Count the labels of the widest row before you settle the composition. Labels take simple HTML
(`<br>`, `<b>`, `<i>`, `<sub>`, `<sup>`); `long_ok=True` exempts a label that has to be long (a
footnote, a table cell) from the word count.

The calls, by purpose (full signatures in `references/api.md`):

| Purpose | Calls |
|---|---|
| Text and maths | `t`, `note`, `dim`, `m(r'\alpha_t \in \mathbb{R}^{d}')` |
| Nodes | `box`, `pill`, `ellipse`, `diamond`, `shape` (45 outlines), `op`, `step`, `barbox`, `tf`, `picture_box`, `icon` |
| Tensors and networks | `cube`, `slabs`, `layers`, `matrix`, `vector`, `mlp`, `graph` |
| Real data | `curve`, `axes`, `bars`, `hist`, `scatter`, `heat`, `gradbar`, `tokens`, `doc`, `table`, `img` |
| Structure | `stack`, `tree`, `taxonomy`, `timeline`, `cycle`, `ribbon`, `legend` |
| Containers | `panel`, `zoom`, `frame`, `tile`, `bracket`, `vbracket`, `container` |
| Connectors | `link` (attached, routed), `join` (outline to outline), `arrow`, `line`, `chain`, `dot`, `flow`, `between`, `zoom_link` |
| Drawings to scale | `polygon` (zones, outlines), `measure` (dimension line), `leader` (call-out), `band` (flow ribbon of a Sankey diagram) |
| Anything else | `raw(style, x, y, w, h, value)` takes any draw.io style string |

Icons are listed in `references/icons.md` and shown in `assets/icons_sheet.png`; palettes are shown
in `assets/palettes_sheet.png`.

### 5. Render, look, lint, repair

`save()` writes the `.drawio`, exports the formats and prints a size line and the lint report.
Then **open the PNG and look at it**. The linter cannot see everything, and a figure that passes
it can still be ugly. Repeat until the report is clean and the picture is right.

What to look for with your own eyes:

- Is the reading order obvious within three seconds, without following arrows around corners?
- Is the new part the most prominent thing on the page?
- Does any text touch a border, another label or an arrow? Does any arrow cross a box or a label?
- Are equal things equal in size, and aligned on common edges and centre lines?
- Is there an empty region that makes the figure look unfinished, or a crowded one?
- Do the icons belong to one family and carry the same visual weight?
- Would the reader miss this element if it were removed? If not, remove it.

Lint codes and what to do:

| Code | Meaning | Repair |
|---|---|---|
| `font` | a label prints below the journal's minimum | enlarge it, or draw fewer things |
| `height`, `bounds` | taller than the page allows, or outside the canvas | re-arrange; never shrink the type |
| `overflow` | text does not fit its box | shorten the label first, widen the box second |
| `overlap` | two separate objects overlap | move one; a label on its own arrow is not reported |
| `cross` | an arrow runs through an object | re-route with `route=`, `mid=`, or explicit points |
| `words` | a label is longer than six words | cut it to one to three words; the caption explains |
| `sparse`, `empty` | a panel or a region is mostly blank | add the mechanism or real data, or cut the canvas |
| `crowded` | a panel is packed | give it room or move a part out |
| `line`, `contrast` | hairlines or pale text | thicken the line, darken the text |
| `repeat` | same containers and palette as a recent figure of another paper | change the look |

An existing file, drawn by hand or by an older script, is checked the same way:

```
python scripts/p2d.py lint Figure1.drawio 180 elsevier
```

### 6. Deliver

Give the user the editable `Figure1.drawio`, the vector `Figure1.pdf`, the raster files the journal
wants (PNG or TIFF at its resolution), the generator script, and a one-sentence caption. Name the
files `Figure1`, `Figure2` and so on, and write "Figure 1" in captions and text unless the
journal's guide prescribes another form. Say which journal preset and width were used, and show
the final picture.

## Freedom

Every dimension of the look is a separate choice in `Fig(...)`:

| Dimension | Argument | Range |
|---|---|---|
| Composition | `layout=` | 17 arrangements, or your own; it is recorded, the coordinates are yours |
| Containers | `panel=`, or `kind=` per panel | 18 treatments, `none`, or your own with `container()` |
| Colour | `palette=` | 19 named palettes or any list of hex colours; `bg=` for the canvas |
| Type | `font=` | 7 pairs or any `(title face, label face)` |
| Corners and outlines | `r=`, `node_stroke=`, `node_sw=` | square to fully round, hairline to heavy |
| Connectors | `arrow=`, `arrow_w=`, `end=` | colour, weight, arrowhead |
| Panel letters | `letters=` | `a`, `A`, `(a)`, `(A)`, `1`, circled digits, or none |

`references/design-space.md` describes each option and when it suits. The lists are a vocabulary,
not a menu: when the paper calls for something that is in none of them, draw it. `container()`
gives a bare container whose decoration you draw yourself, `raw()` accepts any draw.io style
string, and a palette may be taken from the subject itself (the colours of the instrument, the
map, the stain, the brand-neutral colours of the field).

The named `style=` recipes at the end of `references/api.md` are records of looks that have been
used. Do not reach for one by default, and never use the same one for two papers in a row.

The scripts in `examples/` and the sheet `assets/gallery.png` show how far apart the results can
be (the Transformer with its layers, a convolutional network to scale, a recurrent cell, a water
balance as flow bands, a process flow diagram, a dam section to scale, an optical bench, a
stepped-wedge trial design, a logic model, a signalling pathway, the events of a trial).
Read them for how the calls are used. Do not copy their looks; a new paper gets a design of its
own.

## Rules that do not bend

1. **Real content only.** Shapes, counts, class names, values and curves come from the paper or
   its data. Decorative fake data are not allowed; a neutral pattern is acceptable only for a
   tensor whose values are not the point.
2. **Short labels.** One to three words in a box, six at the very most, no sentences. What needs a
   sentence belongs in the caption.
3. **The novelty dominates.** Known components shrink to labelled boxes; the contribution is
   opened up and shown at work. Where the field expects the set-up to take the area (a rig, a
   plant, a study design), the new part gets the contrast instead: the only saturated colour or
   the only frame.
4. **Legal at print size.** Fit the column width of the journal, respect its minimum type size and
   line weight, and keep the figure upright. Never rotate a figure to make it fit.
5. **Icons are real artwork.** Use the built-in vector icons, the user's own pictures, or
   public-domain drawings. Never assemble an icon from rectangles and circles, and never mix icon
   families in one figure. The schematic symbols of a field (a lens, a support, a gauge, a valve,
   a resistor) are drawing conventions, not icons: where the library has no symbol, draw them
   plainly from lines, as the field does.
6. **Arrows mean one thing.** One colour and weight for the main flow; a second, visibly different
   style only for a second meaning (training signal, feedback, optional path). No arrow crosses a
   box or a label, and no two arrows share a segment unless they join at a dot.
7. **Colour means something and is consistent.** The same component has the same hue everywhere in
   the paper. Check the contrast of text on fills; prefer colour-blind-safe palettes (`okabe`,
   `tol_*`) when the journal asks for accessibility.
8. **No legend for what the drawing already says.** A legend is for encodings that cannot be
   labelled in place.
9. **No title, caption or figure number inside the figure**, and no logos.
10. **One look per paper, a different look for the next paper.** Figures of the same paper share
    palette and type; figures of different papers do not share containers and palette.
11. **Editable.** Deliver the `.drawio` with real containers and attached connectors, not a
    flattened picture.
12. **Unpublished work stays with its author.** A figure, its script and the look history belong
    to the paper. Never upload, publish or commit them to a public place, and never reuse the
    content or the look of an unpublished figure as an example for someone else.

Signs of a figure that was produced without thought, to be removed on sight: a row of equal boxes
with arrows and nothing inside them; "Stage 1, Stage 2, Stage 3" bands used by default; gradients
and shadows on everything; a rainbow of unrelated colours; paragraphs inside boxes; emoji; a
legend that repeats the labels; an empty half of the canvas.

## Other jobs

**Redraw a screenshot or a sketch in draw.io.** Look at the picture, list its parts, connectors
and text, decide with the user whether the look is to be kept or improved, then rebuild it with
`p2d` at the journal's size. Text is typed again, never traced.

**Improve an existing `.drawio`.** Run the linter on it, look at the export, and report what is
wrong before changing anything. If the file was edited by the user, change it in place only when
asked; otherwise write a new file beside it.

**Several figures for one paper.** Fix palette, type and corner radius once (keep them in a small
dict at the top of the script) and vary only the composition.

**Results plots.** ROC curves, confusion matrices and training curves as full figures are a job
for a plotting library. The small plots here (`curve`, `bars`, `scatter`, `heat`) are data marks
inside a diagram.

## Reference files

- `references/design-space.md`: every design dimension, with the options and when each suits; how
  `propose` and the history work; layout craft.
- `references/fields.md`: figure conventions by field, with the reporting standards that
  prescribe a figure.
- `references/journals.md`: figure specifications of the large publishers, read from their own
  pages, with the addresses; which values are working defaults.
- `references/api.md`: every call with its arguments.
- `references/icons.md`: the built-in icon names by group.
