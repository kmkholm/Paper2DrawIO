# The design space

A figure made with `p2d` is a set of independent choices. None of them is tied to another, and
none has a default that is meant to be kept. This file lists the options of each dimension, says
what each is good for, and ends with the craft that applies whatever is chosen.

## Contents

1. Composition
2. Container treatments
3. Colour
4. Type
5. Corners, outlines, connectors, panel letters
6. Data marks
7. Outside the lists
8. How `propose` and the history work
9. Layout craft
10. The example scripts

## 1. Composition (`layout=`)

The composition is the arrangement of the parts on the page. `layout=` records the choice (it is
written to the history and used by the proposer); the coordinates are still yours.

| Name | Arrangement | Suits |
|---|---|---|
| `pipeline` | one row of three to six parts, read left to right | a short method with equal steps |
| `serpentine` | two or three rows read as an S; the turn carries the main result | a long method on a wide figure |
| `stacked` | full-width sections from top to bottom | data, model, read-out, details each needing width |
| `tiers` | horizontal bands, one per layer, linked vertically | layered systems: device, edge, cloud; physical, data, application |
| `lanes` | two parallel lanes with hand-offs | offline and online, training and use, two parties of a protocol |
| `hub` | one central part with satellites | a coordinator with clients, a platform with services |
| `tower` | a tall stack with an enlarged detail beside it | deep models, protocol stacks, single-column figures |
| `overview+zoom` | a compact overview strip and enlarged panels of the new parts | when one or two modules are the contribution |
| `branches` | parallel branches from one input that merge | multi-modal fusion, ensembles, parallel treatments |
| `cycle` | a closed loop | control loops, iterative rounds, improvement cycles |
| `tree` | a hierarchy that grows from a root | taxonomies, decompositions |
| `flowchart` | a procedure from top to bottom with side exits | participant flow, screening, decision procedures |
| `model` | constructs joined by hypothesised paths | conceptual and structural models |
| `grid` | equal cards | cases, sites, data sets, conditions, lettered panels |
| `centre` | one large object in the middle with call-outs | apparatus, specimen, map, device |
| `timeline` | phases or events along a time axis | study schedules, longitudinal designs, histories |
| `matrix` | rows by columns | methods by properties, sites by stages |

Compositions combine: a `flowchart` above a `timeline`, an `overview+zoom` whose zoom is a `cycle`,
`tiers` with a `grid` inside one tier. Invent an arrangement when the content has a shape of its
own (a ring of stations, a map, a cross-section).

## 2. Container treatments (`panel=`, or `kind=` on one panel)

How a group of parts is held together. A figure may use one treatment throughout, two with
different meanings (for example `side` for system tiers and `zoom` for the enlarged detail), or
none.

| Name | Look |
|---|---|
| `block` | flat tinted rectangle without border, centred coloured title |
| `grey` | light grey rounded panel with a thin dark border |
| `frame` | white panel with a dark border and a larger title |
| `pastel` | soft colour fill with a coloured border, centred black title |
| `titlebar` | pale panel with a solid coloured bar across the top and an optional letter badge |
| `dashed` | pale panel with a dashed border and a bold italic title |
| `card` | rounded card with a thick coloured border |
| `band` | vertical gradient band with a thin border |
| `tab` | panel with a solid coloured tab that sits on its top edge |
| `ribbon` | white panel with an outlined pill centred on its top edge |
| `side` | panel with a solid vertical strip on the left that carries the rotated title |
| `underline` | no box: a title with a rule and a short coloured accent under it |
| `shadow` | white card with a soft shadow and a small colour tick before the title |
| `corner` | no box: four corner marks and a centred title |
| `bracket` | no box: a square bracket above the group with the title on it |
| `letter` | no box: a bold panel letter and a plain title, as in multi-panel journal figures |
| `zoom` | white rectangle with a heavy dashed coloured border, for the enlarged new part |
| `none` | an invisible container that only keeps its parts together |

Heavier treatments (`titlebar`, `card`, `tab`, `side`) suit systems and applied work with few
panels. Lighter ones (`underline`, `letter`, `corner`, `bracket`, `none`) suit dense figures and
journals with a restrained house look. Engineering block diagrams, participant flows and path
models usually need no containers.

## 3. Colour (`palette=`, `bg=`)

`palette=` takes a name or any list of hex colours. Each colour becomes a `Hue` with a family of
tones: `base`, `pale`, `soft`, `mid`, `deep`, `text` (dark enough to read on white) and `on`
(black or white, whichever reads on the base colour). `f.hue(i)` returns the i-th.
`assets/palettes_sheet.png` shows all of them.

| Group | Palettes | Character |
|---|---|---|
| Colour-blind safe | `okabe`, `tol_bright`, `tol_muted`, `tol_vibrant` | the Okabe-Ito set and Paul Tol's qualitative sets |
| In the manner of journals | `npg`, `aaas`, `lancet`, `jama`, `nejm` | the colour sets associated with those journals' graphics |
| Saturated | `vivid`, `jewel`, `tensor` | strong hues for block panels and tensors |
| Soft | `drawio` | the pastel swatches of the draw.io editor |
| Sober | `ieee`, `slate` | dark blues and greys with one or two accents |
| From nature | `earth`, `ocean`, `forest`, `sunset` | themed sets for environmental, marine, agricultural, energy topics |

Rules that hold for any palette:

- Decide what colour encodes before choosing colours: the stage, the modality, the party, the
  class, the tier, or new against known. One encoding per figure.
- Three or four hues are enough. A fifth needs a reason.
- A figure with black line work and one accent is a legitimate, often the best, choice for
  engineering and clinical journals.
- Colours may come from the subject: the stain of the histology slide, the false-colour map, the
  colour code of the wiring standard.
- `bg=` sets the canvas colour. A dark canvas is for slides and graphical abstracts; journals
  print on white.
- Continuous data use a colour map (`cmap_=`): sequential for magnitudes (`blues`, `viridis`,
  `ylorrd`), diverging for signed values (`rdbu`, `brbg`).

## 4. Type (`font=`)

`font=` takes a name or a `(title face, label face)` pair.

| Name | Title / label | Suits |
|---|---|---|
| `times` | Times New Roman / Times New Roman | IEEE, Elsevier and most engineering journals |
| `serif_sans` | Times New Roman / Helvetica | serif titles over clean labels |
| `sans` | Helvetica / Helvetica | Nature, Springer, Science |
| `arial` | Arial / Arial | Cell Press, PLOS, Frontiers, Wiley |
| `palatino` | Palatino Linotype / Palatino Linotype | MDPI text face, humanities |
| `georgia_sans` | Georgia / Arial | a warmer serif title |
| `cambria` | Cambria / Cambria | Word-set manuscripts and theses |

Use the faces the journal names (`references/journals.md`); several accept only Arial, Helvetica,
Times and Symbol. Three sizes are enough: label (`f.fs`), panel title (`f.fs_t`), small
(`f.fs_s`). Variables are italic (`m()` does it), units and function names upright.

## 5. Corners, outlines, connectors, panel letters

| Argument | Effect |
|---|---|
| `r=` | corner radius of boxes in pixels: 0 square (engineering), 4 to 8 soft, 14 and more round |
| `node_stroke=`, `node_sw=` | colour and weight of box outlines: a dark colour, or `'hue'` for each box's own hue |
| `arrow=`, `arrow_w=` | connector colour (hex or `'hue0'`) and weight; 1.2 to 1.6 for dense figures, 2 and more for few parts |
| `end=` | arrowhead: `block`, `classic`, `open`, `oval`, `diamond`, `none` |
| `letters=` | panel lettering: `'a'`, `'A'`, `'(a)'`, `'(A)'`, `'1'`, a circled digit, or `None` |
| `title_align=` | `left` or `center` for panel titles |
| `op=` | operator circles `outline` or `solid` |

`link(a, b, route=...)` draws connectors that stay attached when the user moves a box:
`auto`, `straight`, `hv`, `vh`, `hvh`, `vhv`, with `mid=` for the position of the middle segment
and `src=` / `dst=` for the sides. `join(a, b)` runs along the line of centres from outline to
outline, for ellipses, diamonds, hubs and graphs. Labels on arrows take `lpos` (0 to 1 along the
path), `loff` (offset) and `lbg` (a background that interrupts the line).

## 6. Data marks

The marks are what separate a figure of this paper from a figure of any paper. Draw the real
material the paper has.

| The paper has | Draw | Call |
|---|---|---|
| images, scans, micrographs | picture tiles of real samples | `img`, `tile`, `picture_box(img=)` |
| tensors, embeddings, attention | cell matrices, cuboids, stacks of maps with their shapes | `matrix`, `vector`, `cube`, `slabs`, `dim` |
| text, logs, code, clauses | token strips and document thumbnails with the real lines | `tokens`, `doc` |
| signals, time series | curve tiles from real samples | `axes`, `curve` |
| graphs, topologies | node-link drawings at chosen points | `graph` |
| devices, machines | vector icons in white boxes | `icon`, `picture_box` |
| people, samples, records | boxes that state n = | `box`, `stack` |
| constructs, hypotheses | ellipses, indicator boxes, labelled paths | `ellipse`, `join(label=)` |
| scores, rates, losses | small read-outs with the numbers | `bars`, `gradbar`, `table`, `scatter` |
| equations, transfer functions | equation chips | `box(m(...))`, `tf` |
| categories | trees or columns | `tree`, `taxonomy` |
| schedules | a time axis | `timeline` |

`matrix(values=...)` takes the real numbers when the paper has them; without values it draws a
neutral seeded pattern, which is acceptable only where the values are not the point. Curves, bars
and scatter points are always real or computed from the stated model.

## 7. Outside the lists

Nothing obliges a figure to use a listed treatment.

```python
# a container treatment of your own: a header line and a numbered disc
c = f.container(40, 60, 420, 220, fill='#fbfaf7', stroke='none', name='Sampling')
with c:
    f.line((40, 60), (460, 60), color=f.hue(2).base, sw=3)
    f.step(1, 58, 60, hue=2)
    f.t('Sampling', 78, 48, 200, 26, bold=True, align='left', title=True)

# any draw.io shape by its style string
f.raw('shape=mxgraph.flowchart.sort;whiteSpace=wrap;html=1;fillColor=#fff2cc;strokeColor=#d6b656;',
      520, 120, 80, 80, 'sort')

# a palette taken from the subject
f = Fig(journal='wiley', palette=['#5b3a29', '#a3b18a', '#588157', '#dda15e'], font=('Georgia', 'Arial'))
```

Style strings can be copied from draw.io itself: draw the shape, then Edit > Edit Style.

## 8. How `propose` and the history work

`propose(title, field, venue, content)` scores the compositions against the words of the paper
(for example "trial", "participants" and "randomised" point to `flowchart`; "tier", "gateway" and
"cloud" to `tiers`; "hypotheses" and "mediation" to `model`), keeps the three best that differ,
and for each picks a container treatment that suits the composition, a palette that suits the
venue, a type pair from the journal preset, and corners, connectors and letters. It avoids the
container and palette of the figures in the history and varies the remaining choices with the
title, so two papers do not receive the same set. It also lists the data marks that the words of
the paper suggest.

The history is the file `~/.paper2drawio/history.json` (or the folder named by `P2D_HOME`).
`save()` appends the composition, container treatment, palette and type of each figure;
`python p2d.py history` prints it. The linter raises `repeat` when a recent figure saved in a
different folder used the same container treatment and palette. Figures saved in the same folder
are taken to belong to one paper and may share a look. Pass `history=False` to `save()` for drafts
and tests.

The proposer knows only words. It cannot know that the figure must sit beside another figure,
that the editor asked for a single column, or that the field has a convention it does not list.
Those considerations override it.

## 9. Layout craft

- **Grid.** Choose a margin (12 to 20 px), a gutter and a small set of box sizes, and keep to
  them. Equal things get equal boxes; edges and centre lines align.
- **Hierarchy.** The eye should land on the contribution first: the largest area, the strongest
  colour or the only saturated colour, the heaviest outline. Everything known is quieter.
- **Reading order.** Left to right, then top to bottom, unless the field reads the figure
  otherwise (a protocol stack from the bottom, a flowchart downwards). One direction per figure;
  a serpentine turns once per row, at the edge.
- **Spacing.** Space inside a container is smaller than space between containers. A gap between
  two boxes should hold an arrow of at least 18 px.
- **Arrows.** Orthogonal routes with one or two bends; the same side of every box for entries and
  the opposite side for exits; a dot where a line branches; labels beside the line, not on a
  corner.
- **Text.** One to three words. Sentence case. No full stops. The same term for the same thing as
  in the manuscript.
- **Density.** A panel between about one fifth and four fifths filled looks deliberate. Emptier
  panels are shrunk or given the mechanism they stand for; fuller ones are split.
- **Height.** Wide figures of 0.4 to 0.6 height-to-width sit well at the top of a two-column page;
  single-column figures may be taller than wide.
- **White.** The background is white and most of the figure is white. Tints are pale; saturated
  colour is used in small areas.

## 10. The example scripts

`examples/` holds eleven generators, one per kind of figure: three textbook network architectures
and eight invented studies from eight other fields.
They exist to show how the calls are used and how different the results can be. A new paper does
not take the look of any of them. Several use a composition that is in no list: `layout=` accepts
any word, and the coordinates are yours.

| Script | Field | Composition | Main calls | Palette, type | Preset |
|---|---|---|---|---|---|
| `ex_transformer.py` | machine learning | two rows, encoder over decoder | `tokens`, `bracket`, `heat`, `matrix`, `bars` | own, sans | ACM double |
| `ex_convnet.py` | machine learning | feature maps to scale | `slabs`, `heat`, `vector` | grey with one accent, times | IEEE double |
| `ex_lstm_cell.py` | machine learning | signal diagram of one cell | `op`, `arrow`, `m` | own, times | IEEE single |
| `ex_sankey_water.py` | hydrology | flow bands | `band`, `vbracket` | own, arial | Wiley double |
| `ex_process_flow.py` | chemical engineering | process flow diagram | `icon` (process symbols), `table` | black line work, arial | MDPI double |
| `ex_cross_section.py` | geotechnical engineering | section to scale | `polygon`, `measure`, `leader` | own earth tones, sans | Springer double |
| `ex_optical_bench.py` | physics | bench layout | `line`, `ellipse`, `curve` | own beam colours, sans | Science 1.5 column |
| `ex_stepped_wedge.py` | public health | design matrix | `box` grid, `vbracket`, `dot` | own, sans | Lancet double |
| `ex_logic_model.py` | programme evaluation | columns under a ribbon | `ribbon`, `link`, `pill` | own, sans | Taylor & Francis double |
| `ex_signalling_pathway.py` | cell biology | cell cartoon | `ellipse`, `op`, `join` | own, arial | Cell 1.5 column |
| `ex_trial_sequence.py` | experimental psychology | staircase on a time arrow | `box`, `arrow`, `table` | dark screens, arial | Frontiers single |

`assets/gallery.png` shows them side by side.
