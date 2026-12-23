"""Composition: one row of feature maps drawn to scale.  Field: machine learning (LeNet-5).
Look: grey line work with one accent; every map is a flat sheet whose side is the true map size (3 px per unit), the
sliding window is joined to the unit it feeds, and the sizes stand under every stage.
The published network: 32 x 32 input, 6 @ 28 x 28, 6 @ 14 x 14, 16 @ 10 x 10, 16 @ 5 x 5, then 120, 84 and 10 units.
The digit and the class scores are illustrative."""
from _common import out
from p2d import Fig

f = Fig(journal='ieee', width='double', H=232, layout='feature maps', panel='none', font='times', r=0,
        palette=['#64748b', '#b45309', '#0f766e'], arrow='#1f2937', arrow_w=1.3, end='classic')
INK, ACC = '#1f2937', '#b45309'
U, YF = 3.0, 94                                  # pixels per unit of a map, centre line of the front maps
CONV, POOL = 0, 2

# input: a digit on a 32 x 32 grid
img = [[0.0] * 32 for _ in range(32)]
for r in range(7, 10):
    for c in range(9, 24):
        img[r][c] = 1.0
for r in range(9, 27):
    c = int(round(23 - (r - 9) * 10 / 17.0))
    for k in (-1, 0, 1):
        img[r][c + k] = 1.0
inp = f.heat(24, YF - 48, 96, 96, img, cmap_=['#ffffff', '#111827'], border=INK)
win = f.box(inp.x + 11 * U, inp.y + 5 * U, 5 * U, 5 * U, fill='none', stroke=ACC, sw=1.8, role='deco')


def maps(x, side, n, hue, dx):
    """n square maps of the given side, the front one centred on the line; returns (front map, right edge)."""
    s = side * U
    b = f.slabs(x, YF - s / 2, s, s, n=n, hue=hue, dx=dx, dy=-dx)
    return b, x + s + (n - 1) * dx


def bar(x, units, hue):
    return f.box(x, YF - units / 2.0, 12, units, fill=f.hue(hue).soft, stroke=f.hue(hue).deep, sw=1.1)


c1, r1 = maps(214, 28, 6, CONV, 6)
s2, r2 = maps(424, 14, 6, POOL, 6)
c3, r3 = maps(592, 10, 16, CONV, 3.2)
s4, r4 = maps(766, 5, 16, POOL, 3.2)
c5 = bar(925, 120, CONV)
f6 = bar(1033, 84, CONV)
scores = [0.01, 0.0, 0.02, 0.01, 0.0, 0.0, 0.0, 0.93, 0.01, 0.02]
outv = f.vector(1141, YF - 60, 10, cell=12, values=scores, vertical=True, cmap_=['#eef1f4', ACC])
for d in (0, 7, 9):                              # the ten classes, the winning one in the accent
    f.t(str(d), 1158, YF - 60 + d * 12 - 5, 20, 22, fs=f.fs_s, align='left', bold=d == 7, color=ACC if d == 7 else f.mute)

# the window on the input and the unit of the first map that it feeds
unit = f.box(c1.x + 11 * U, c1.y + 5 * U, 5, 5, fill=ACC, stroke='none', role='deco')
f.line((win.r, win.y), (unit.x, unit.y), color=ACC, sw=1.0)
f.line((win.r, win.b), (unit.x, unit.b), color=ACC, sw=1.0)

steps = [(inp.r, c1.x, 'conv 5×5'), (r1, s2.x, 'pool 2×2'), (r2, c3.x, 'conv 5×5'), (r3, s4.x, 'pool 2×2'),
         (r4, c5.x, 'conv 5×5'), (c5.r, f6.x, 'dense'), (f6.r, 1141, 'dense')]
for a, b, name in steps:
    f.arrow((a + 7, YF), (b - 7, YF), label=name, lpos=0.5, loff=(0, 14), litalic=False)

names = [((inp.x + inp.r) / 2, 'Input', '32 × 32'), ((c1.x + r1) / 2, 'C1', '6 @ 28 × 28'), ((s2.x + r2) / 2, 'S2', '6 @ 14 × 14'),
         ((c3.x + r3) / 2, 'C3', '16 @ 10 × 10'), ((s4.x + r4) / 2, 'S4', '16 @ 5 × 5'), (c5.cx, 'C5', '120'),
         (f6.cx, 'F6', '84'), (1147, 'Output', '10 classes')]
for cx, name, size in names:
    f.t(name, cx - 60, YF + 82, 120, 22, bold=True)
    f.t(size, cx - 60, YF + 104, 120, 22, fs=f.fs_s, color=f.mute)

if __name__ == '__main__':
    f.save(out('ex_convnet'), formats=('png',), dpi=180, history=False)
