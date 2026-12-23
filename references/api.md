# p2d call reference

Generated from `scripts/p2d.py` (`python scripts/p2d.py api`). Coordinates and sizes are canvas pixels; the canvas is
6.667 px per printed millimetre, and `f.pt(n)` gives the pixel size that prints at n points. Calls that draw a box
return a `Box` with `x y w h r b cx cy`, the anchors `left right top bottom c`, `at(fx, fy)`, `pad(d)`, `cols(n, gap)`
and `rows(n, gap)`; pass boxes to `link`, `join`, `chain`, `note` and `dim`.

### `Fig(W=None, H=600, style=None, palette=None, font=None, journal='generic', width='double', name='Figure', label_pt=None, title_pt=None, small_pt=None, layout=None, bg='#ffffff', **variant)`

A figure. style = a STYLES key; journal = a JOURNALS key; width = 'single' | 'onehalf' | 'double' | mm. The canvas is W = width_mm x 6.667 pixels unless W is given, so a default label (7.5 pt) and a default title (9 pt) print at a legal size. Sizes passed as fs= are canvas pixels; f.pt(8) gives the pixel size that prints at 8 pt.

### `f.pt(points)`

Canvas pixel size that prints at this many points.

### `f.hue(h)`

Hue from an index into the palette, a hex colour, a Hue, or None (neutral grey).

### `f.group()`

New group number: parts drawn by one primitive share it, so the linter treats them as one object.

### `f.t(s, x, y, w=None, h=None, fs=None, bold=False, italic=False, color=None, align='center', valign='middle', title=False, vertical=False, bg=None, long_ok=False, grp=None, z=2, rot=0)`

Free text. w or h left out are measured from the text. vertical=True writes upwards in a narrow box (a row or axis title); rot= turns the text by degrees about its centre (a label along a slope). Labels everywhere take simple HTML: <br>, <b>, <i>, <sub>, <sup>. long_ok=True exempts a label that has to be long (a footnote, a table cell) from the word count.

### `f.note(s, ref, where='below', gap=4, fs=None, color=None, bold=False, italic=False, w=None, long_ok=False, grp=None)`

Short label placed next to a box: where = below | above | left | right.

### `f.dim(s, ref, where='below', gap=3, fs=None)`

Tensor-shape or size label in the style's accent colour, e.g. f.dim('(n×768)', cube).

### `f.box(x, y, w, h, text='', hue=None, fill=None, stroke=None, sw=None, r=None, fs=None, bold=False, italic=False, fc=None, solid=False, vertical=False, dashed=False, grad=None, hatch=False, align='center', valign='middle', title=False, shape=None, extra='', role='node', long_ok=False, grp=None, z=0, pad=10, rot=0)`

Labelled box. hue = palette index (soft fill, deep border); solid=True fills with the full colour. w=None sizes the box to its text. shape = a SHAPES key for a non-rectangular outline.

### `f.pill(x, y, w, h, text='', hue=None, kind='soft', **kw)`

Rounded pill. kind = soft | solid | grad | hatch | outline.

### `f.shape(kind, x, y, w, h, text='', hue=None, direction=None, **kw)`

Any SHAPES outline: diamond, cylinder, document, cloud, hexagon, trapezoid, parallelogram, sum ... direction = north | south | east | west turns an outline that points one way (a triangle points east).

### `f.diamond(cx, cy, w, h, text='', hue=None, **kw)`

Decision diamond centred at (cx, cy).

### `f.ellipse(cx, cy, w, h, text='', hue=None, **kw)`

Ellipse centred at (cx, cy): a latent construct, a state, a set.

### `f.op(cx, cy, sym='+', r=None, hue=None, kind=None, fs=None)`

Operator circle (+, ×, Σ, σ, ⊕, ·, C ...) centred at (cx, cy).

### `f.step(n, cx, cy, r=None, hue=None)`

Numbered step circle (black unless a hue is given).

### `f.cube(x, y, w, h, hue=0, text='', depth=None, fill=None, fs=None, fc=None, flip=True, bold=True)`

3-D feature cuboid. The label sits on the front face.

### `f.slabs(x, y, w, h, n=3, hue=0, dx=7, dy=-7, text='', fill=None, fs=None)`

Stack of n feature maps drawn back to front; (x, y, w, h) is the front one.

### `f.layers(x, y, labels, w=None, h=150, gap=6, hues=None, fills=None, fs=None, arrows=True, stroke='#444444')`

Row of narrow vertical layer bars with rotated labels. Returns the list of bars.

### `f.panel(x, y, w, h, title='', hue=0, kind=None, letter=None, fill=None, title_color=None, fs=None)`

Container for one part of the figure, drawn in the style's own way. Use as `with f.panel(...) as p:` so the parts drawn inside move with it in draw.io; p.inner is the area below the title.

### `f.tile(x, y, w, h, hue=0, label=None, sw=2.4, r=5, fill='#ffffff', fs=None)`

White tile with a thick coloured border for a picture or a data mark; the label goes below it.

### `f.barbox(x, y, w, h, text='', hue=0, bar=5, fs=None, bold=False)`

White node with a thin coloured bar along its top edge.

### `f.zoom(x, y, w, h, title='', hue=0, **kw)`

Dashed detail panel for the novel block.

### `f.frame(x, y, w, h, title='', **kw)`

Thin outer phase frame (white, dark border, centred title).

### `f.bracket(x1, x2, y, title='', side='top', depth=10, color=None, fs=None, sw=1.5, bold=True)`

Square bracket that marks a lane, with its title outside the bracket. side = top | bottom.

### `f.vbracket(y1, y2, x, title='', side='left', depth=10, color=None, fs=None, sw=1.5)`

Vertical bracket beside a group of rows, with its title (written upwards) outside the bracket. side = left | right.

### `f.arrow(*pts, color=None, sw=None, dashed=False, end=None, start='none', label=None, lfs=None, lcolor=None, lpos=0.5, loff=(0, -11), litalic=True, lbg=None, lbold=False, curved=False, rounded=False, size=None, jump=False, z=1, _src=None, _dst=None, _sx=None, _dx=None)`

Arrow through the given points: f.arrow((x1, y1), (x2, y2), ...). end/start = block | open | classic | oval | diamond | none. label is placed beside the path at lpos (0..1 along its length) shifted by loff.

### `f.line(*pts, **kw)`

Plain line through the points (no arrowhead): a rule, an axis, a guide.

### `f.link(a, b, route='auto', src=None, dst=None, mid=None, gap=0, **kw)`

Arrow from box a to box b that stays attached to both in draw.io. route = auto | straight | hv | vh | hvh | vhv; src/dst = left | right | top | bottom or an (fx, fy) fraction; mid = the x (hvh) or y (vhv) of the middle segment.

### `f.join(a, b, gap=0, **kw)`

Straight arrow between the outlines of two shapes along the line of their centres (ellipses and diamonds included): the connector of path models, hubs and graphs. It stays attached in draw.io.

### `f.dot(x, y, r=4, color=None)`

Junction dot where a line branches.

### `f.chain(boxes, **kw)`

Link consecutive boxes.

### `f.flow(cx, cy, direction='east', color='#8a929c', w=26, h=36)`

Fat block arrow between panels, centred at (cx, cy). direction = east | west | south | north.

### `f.between(a, b, **kw)`

Fat block arrow centred in the gap between two panels.

### `f.zoom_link(small, big, color=None, sw=1.2)`

Two dashed guide lines from a small block to its detail panel.

### `f.matrix(x, y, rows, cols, cell=None, values=None, cmap_='blues', stack=1, sdx=6, sdy=-6, stroke='#333333', sw=0.8, seed=0, text=False, fmt='%.2f', fs=None, vmin=None, vmax=None, gap=None, mark=None, mark_color='#c2185b')`

Tensor drawn as a grid of coloured cells. rows/cols may be (n, m): n cells, an ellipsis gap, then m cells. values = 2-D list (real numbers from the paper where you have them); None draws a neutral seeded pattern. stack > 1 draws copies behind (channels, heads). mark = (r0, c0, r1, c1) outlines a block of cells.

### `f.vector(x, y, n, cell=None, values=None, cmap_='blues', vertical=False, **kw)`

One row (or column) of cells.

### `f.heat(x, y, w, h, data, cmap_='viridis', border='#333333', vmin=None, vmax=None, px=6)`

Heat-map of a 2-D array as an embedded picture (use matrix() for small tensors that should stay editable).

### `f.img(src, x, y, w=None, h=None, border=None, px=700, jpeg=False, crop=True)`

Embed a picture (path or PIL image). Give w or h; the other follows the aspect ratio.

### `f.polygon(pts, fill='#cccccc', stroke='none', sw=1.0, opacity=None, role='deco', grp=None, z=0)`

Filled polygon through absolute points (funnels, area under a curve, custom outlines).

### `f.band(x1, a1, b1, x2, a2, b2, fill='#999999', opacity=55, n=20, stroke='none', grp=None)`

Flow band from the vertical span (x1, a1..b1) to the span (x2, a2..b2) with an eased S-shape: one ribbon of a Sankey or alluvial diagram. Make its thickness proportional to the quantity that it carries.

### `f.measure(p1, p2, text='', color=None, fs=None, tick=6, sw=1.0, gap=3)`

Dimension line of an engineering drawing between two points on one horizontal or one vertical line: thin line, arrowheads at both ends, end ticks, and the size written above (or to the left of) its middle.

### `f.leader(text, to, at, color=None, fs=None, sw=1.0, dot=2.6, bold=False, italic=False)`

Call-out of a technical drawing: `text` written at the point `at`, joined by a thin line to a dot on the part at `to`. Use it where a part is too small or too crowded to carry its own label.

### `f.curve(x, y, w, h, ys, xs=None, color=None, sw=1.8, ymin=None, ymax=None, fill=None, dashed=False, grp=None, fill_to=None)`

Line plot of real values inside the rectangle (loss curve, ROC, signal trace). fill = colour between the curve and the value fill_to (the bottom of the rectangle unless given).

### `f.axes(x, y, w, h, xlabel='', ylabel='', color='#333333', sw=1.1, frame=False, fs=None, fill=None, grp=None)`

Plot frame: an L-shaped pair of axes, or a full box when frame=True. Draw it before the curves.

### `f.bars(x, y, w, h, values, hues=None, colors=None, vmax=None, gap=0.28, horizontal=False, labels=None, fmt=None, fs=None, stroke='none', track=None)`

Bar chart of real values inside the rectangle. Returns the bars. horizontal=True with labels= and fmt= gives a labelled ranking; track = colour of the empty remainder of each bar.

### `f.hist(x, y, w, h, counts, color=None, **kw)`

Histogram: bars() without gaps.

### `f.gradbar(x, y, w, h, c1, c2, marker=None, mlabel=None, lo=None, hi=None, r=None)`

Colour scale bar with an optional marker at marker in [0, 1].

### `f.tokens(x, y, labels, h=None, gap=4, w=None, hue=None, fills=None, mark=(), mark_hue=4, fs=None, r=4, stroke=None, pad=7)`

Row of token boxes sized to their text. mark = indices drawn in the accent colour.

### `f.doc(x, y, w, h, lines, fs=None, mono=False, mark=None, fill='#fffdf0', stroke='#b59b00', pad=8, mark_fill=None, align='left')`

Thumbnail of a text document, log or code listing: real lines, with marked lines shaded. A line may be a (term, text) pair; mark = set of line indices, or {index: colour}.

### `f.table(x, y, col_w, row_h, rows, header=True, hue=0, fs=None, fills=None, bold=(), stroke='#333333', align='center')`

Small table of real values. fills = {(row, col): colour}, which also overrides the header tint; bold = set of (row, col); row_h is one height for all rows. Returns a Box around the whole table.

### `f.mlp(x, y, w, h, layers=(4, 6, 6, 3), r=None, hues=None, edge='#9aa3ad', sw=0.6)`

Fully connected network sketch.

### `f.graph(pts, edges, r=8, hues=None, hue=0, labels=None, edge='#777777', sw=1.2, mark=(), mark_hue=4, fs=None)`

Node-link graph at explicit points. hues = per-node palette indices; mark = edges drawn bold.

### `f.tree(spec, x, y, w, h, box_w=None, box_h=None, hues=None, fs=None, orient='h', r=None)`

Tidy tree / taxonomy. spec = (label, [children...]) nested; orient 'h' grows to the right, 'v' downwards.

### `f.timeline(x, y, w, events, hue=0, fs=None, tick=7, sw=2.0, above=True)`

Horizontal time axis. events = [(position 0..1, label, sub-label or '')].

### `f.cycle(cx, cy, radius, labels, node_w=None, node_h=None, hues=None, fs=None, start=-90, clockwise=True, **kw)`

Circular process (action-research cycle, PDCA, life cycle). Returns the node boxes.

### `f.stack(x, y, w, texts, h=None, gap=22, arrows=True, **kw)`

Vertical column of boxes joined by arrows (participant flow, protocol steps). h = one height or a list.

### `f.tf(x, y, w, h, num, den, **kw)`

Transfer-function block: numerator over denominator.

### `f.legend(x, y, items, cols=None, frame='dashed', fs=None, title=None, row_h=None, sw_w=None, gap=14, pad=10)`

Legend. items = [(kind, colour or hue index, label)]; kind = box | pill | dot | line | dash | arrow | hatch.

### `f.scatter(x, y, w, h, xs, ys, color=None, r=2.4, xlim=None, ylim=None, hues=None, grp=None)`

Points of real values inside the rectangle (measured against predicted, an embedding, a calibration plot).

### `f.ribbon(x, y, w, h, labels, hues=None, fs=None, solid=True, gap=3)`

Row of interlocking chevrons: the stages of the paper at a glance, above the panels that detail them.

### `f.taxonomy(x, y, w, root, groups, hues=None, fs=None, gap=12, vgap=6, item_h=None, head_h=None, root_fill='#1f2a44')`

Classification figure: a root box, one coloured header per branch and the branch's items listed under it. groups = [(branch title, [item, ...]), ...]. Returns (root box, header boxes, lowest y).

### `f.container(x, y, w, h, fill='none', stroke='none', sw=1.5, r=0, dashed=False, name='', extra='')`

Bare container for a panel treatment of your own: draw its title and decoration yourself inside `with`.

### `f.raw(style, x, y, w, h, value='', role='node', **kw)`

Any draw.io style string, for a shape that this library has no call for.

### `f.icon(name, x, y, h=None, w=None, color=None, fill='#ffffff', label=None, lfs=None, where='below')`

Built-in vector icon by name (see ICONS / `python p2d.py icons`). Give h (or w); the aspect ratio is kept.

### `f.picture_box(x, y, w, h, label, icon=None, img=None, side='left', hue=None, pic=None, fs=None, **kw)`

White rounded box that holds an icon or a picture plus a short label (side = left | top).

### `f.xml()`

The figure as an uncompressed draw.io document.

### `f.save(base, formats=('pdf', 'png'), dpi=600, lint=True, history=True, strict=False, quiet=False)`

Write base.drawio, export the formats (pdf, png, svg, tiff, jpg) with draw.io, lint, log the look. PNG/TIFF are rendered at `dpi` for the figure's printed width.

### `f.lint(max_words=6, sparse=0.16, crowded=0.86)`

Quality checks. Returns [(level, code, message)], level E = must fix, W = fix unless deliberate, I = note.

### `m(tex)`

Small LaTeX-to-label converter: m(r'X \in \mathbb{R}^{L \times d}') -> italic letters, sub/superscripts, symbols.

### `propose(title='', field='', venue='generic', content='', n=3, recent=5)`

Three different designs for one paper. Each is a full set of independent choices (composition, container treatment, palette, type, corners, connectors, panel letters, data marks) worked out from the words of the paper, the venue and the looks of the last `recent` figures, which it avoids. They are starting points: change any choice, or draw a treatment that is in none of the lists with container() and raw().

### `venue_key(venue)`

JOURNALS key for a journal or publisher name ('IEEE Transactions on ...' -> 'ieee'); 'generic' if unknown.

### `cmap(name, v)`

Colour of value v in [0, 1]. name: a CMAPS key, a list of hex stops, or one hex colour (pale-to-colour ramp).

### `mix(a, b, t)`

Colour between a (t=0) and b (t=1).

### `tint(c, t=0.85)`

Lighter colour: t is the share of white.

### `shade(c, s=0.25)`

Darker colour: s is the share of black.

### `readable(c, on='#ffffff', target=4.5)`

Darken c until it can be used as text on a white (or given) background.

### `ink_on(fill)`

Black or white text, whichever reads better on this fill.

### `text_size(s, fs, family='Times New Roman', bold=False, wrap=None)`

(width, height, lines) of a label; wrap = box width for wrapped text.

### `union(*boxes)`

Smallest Box that holds all the given boxes.

### `lint_file(path, width_mm=180, journal='generic', max_words=6)`

Lint an existing uncompressed .drawio file (one drawn by hand or by an older script).

### `icons(group=None)`

Names of the built-in icons, optionally of one group.

## Names

**Compositions (`layout=`)**: `pipeline`, `serpentine`, `stacked`, `tiers`, `lanes`, `hub`, `tower`, `overview+zoom`, `branches`, `cycle`, `tree`, `flowchart`, `model`, `grid`, `centre`, `timeline`, `matrix`, or a word of your own (`layout=` is a record of the choice)

**Container treatments (`panel=`, or `kind=` on one panel)**: `block`, `grey`, `frame`, `pastel`, `titlebar`, `dashed`, `card`, `band`, `tab`, `ribbon`, `side`, `underline`, `shadow`, `corner`, `bracket`, `letter`, `zoom`, `none`

**Palettes (`palette=`)**: `vivid`, `okabe`, `tol_bright`, `tol_muted`, `tol_vibrant`, `npg`, `lancet`, `jama`, `nejm`, `aaas`, `jewel`, `drawio`, `ieee`, `earth`, `ocean`, `slate`, `forest`, `sunset`, `tensor`, or a list of hex colours

**Type (`font=`)**: `times` (Times New Roman / Times New Roman), `serif_sans` (Times New Roman / Helvetica), `sans` (Helvetica / Helvetica), `arial` (Arial / Arial), `palatino` (Palatino Linotype / Palatino Linotype), `georgia_sans` (Georgia / Arial), `cambria` (Cambria / Cambria), or a (title face, label face) pair

**Colour maps (`cmap_=`)**: `blues`, `brbg`, `cividis`, `cyan`, `greens`, `greys`, `lime`, `magenta`, `magma`, `oranges`, `purples`, `rdbu`, `reds`, `sand`, `teal`, `viridis`, `yellow`, `ylgnbu`, `ylorrd`, a list of hex stops, or one hex colour

**Outlines (`shape()`, `box(shape=)`)**: `actor`, `arrow`, `banner`, `bracket`, `callout`, `card`, `cloud`, `cone`, `cross`, `cylinder`, `datastore`, `delay`, `diamond`, `display`, `document`, `donut`, `double_arrow`, `drop`, `ellipse`, `flash`, `hexagon`, `internal_storage`, `isocube`, `layered`, `manual_input`, `no`, `note`, `octagon`, `off_page`, `or`, `parallelogram`, `person`, `process`, `pyramid`, `rect`, `star`, `step`, `sum`, `tape`, `terminator`, `tick`, `trapezoid`, `triangle`, `wave`, `x`

**Journal presets (`journal=`)**: `generic`, `nature`, `scirep`, `science`, `cell`, `ieee`, `elsevier`, `springer`, `wiley`, `plos`, `mdpi`, `acm`, `frontiers`, `tandf`, `lncs`, `lancet`, `thesis`

**Other design keys of `Fig(...)`**: `r` corner radius, `arrow` connector colour (a hex colour or `hueN`), `arrow_w` width,
`end` arrowhead (block, open, classic, oval, diamond, none; `baseDash` gives the bar of an inhibition), `node_stroke` and `node_sw` box outline, `letters` panel
lettering (`a`, `A`, `(a)`, `(A)`, `1`, a circled digit, or None), `title_align`, `op` operator circles (outline or solid),
`dim` colour of size labels, `bg` canvas colour.

**Recorded recipes (`style=`)**: `free`: Neutral base: set every design dimension yourself (panel=, palette=, font=, arrow=, r=, letters= ...).; `blocks`: Flat colour block panels, 3-D feature cuboids, operator circles, dashed zoom panels, no legend.; `tensor`: Tensors drawn as gradient cell matrices, grey rounded block panels, x = + operators.; `phases`: Phase frames, pastel sub-panels, icon boxes, maroon elbow arrows, cyan decision diamonds.; `lanes`: White background, lanes marked by brackets, numbered step circles, icons, dashed legend.; `titlebar`: White-tint panels with a solid coloured title bar and a lettered badge.; `dashed`: Dashed pastel panels with bold-italic titles, pills, token strips and a legend row.; `cards`: Rounded cards with thick coloured borders, picture tiles, fat grey arrows between cards.; `stageflow`: Pastel stage bands with output labels on the arrows (the v2 look, kept for old figures).; `clinical`: Participant-flow and study-design charts: plain boxes with n =, exclusion side boxes.; `concept`: Conceptual frameworks and path models: constructs, hypotheses, moderators, coefficients.; `process`: Engineering block diagrams, control loops, circuits and process flow with standard symbols.; `nature`: Multi-panel figure with bold lower-case panel letters, thin lines, sans-serif, restrained colour.
