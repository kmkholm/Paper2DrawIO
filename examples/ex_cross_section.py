"""Composition: section drawn to scale.  Field: geotechnical engineering (an instrumented embankment dam).
Look: filled zones, dimension lines, call-outs with leaders, instrument marks, a scale bar and a table of readings.
Invented dam; 5 pixels are one metre."""
from _common import out
from p2d import Fig

f = Fig(journal='springer', width='double', H=378, layout='section', panel='none', font='sans', r=0,
        palette=['#b08d57', '#3b82c4', '#8d99ae'], arrow='#1b1f24', arrow_w=1.2, end='classic')
INK, WATER, G = '#1b1f24', '#2f78b7', 208        # line colour, water colour, y of the ground line


def P(x_m, h_m):
    """Canvas point of a position in metres: x from the upstream toe, h above the ground."""
    return 200 + 5 * x_m, G - 5 * h_m


# ground: alluvium over bedrock, and the reservoir
f.polygon([(30, G), (1130, G), (1130, G + 60), (30, G + 60)], fill='#eadfc8')
f.polygon([(30, G + 60), (1130, G + 60), (1130, G + 108), (30, G + 108)], fill='#cdc8c0')
f.polygon([(30, P(0, 19.5)[1]), P(58.5, 19.5), P(0, 0), (30, G)], fill='#cfe6f5')
f.line((30, G + 60), (1130, G + 60), color='#7d7468', sw=1.2, dashed=True)
# the dam: shell, core with its cut-off, drain with the rock toe
f.polygon([P(0, 0), P(72, 24), P(80, 24), P(140, 0)], fill='#e6cfa6', stroke=INK, sw=1.5)
f.polygon([P(66, 0), P(74, 23), P(78, 23), P(86, 0)], fill='#9c6b43', stroke=INK, sw=1.1)
f.polygon([P(71, 0), P(81, 0), P(79, -12), P(73, -12)], fill='#9c6b43', stroke=INK, sw=1.1)
f.polygon([P(88, 1.4), P(124, 1.4), P(128, 4.8), P(140, 0), P(88, 0)], fill='#8d99ae', stroke=INK, sw=1.1)
f.line((30, G), P(0, 0), color=INK, sw=1.5)
f.line(P(140, 0), (1130, G), color=INK, sw=1.5)
# water level and the seepage line through the dam
f.line((30, P(0, 19.5)[1]), P(58.5, 19.5), color=WATER, sw=1.6)
f.line(P(58.5, 19.5), P(64, 19.0), P(69, 18.0), P(79, 8.5), P(86, 2.6), P(92, 1.4), color=WATER, sw=1.8, dashed=True, curved=True)
f.shape('triangle', 104, P(0, 19.5)[1] - 15, 16, 13, direction='south', fill='#ffffff', stroke=WATER, sw=1.3, role='deco')
f.t('Water level 19.5 m', 126, P(0, 19.5)[1] - 28, 190, 22, fs=f.fs_s, align='left', color=WATER)

f.t('Reservoir', 60, G - 60, 110, 22, italic=True, color='#1d5c91')
f.t('Rockfill shell', 300, G - 32, 150, 22)
f.t('Alluvium', 60, G + 18, 100, 22, italic=True)
f.t('Bedrock', 60, G + 72, 100, 22, italic=True)
f.leader('Clay core', P(76, 14), (662, G - 172))
f.leader('Drain and rock toe', P(126, 0.8), (858, G + 30))
f.t('1 : 3', 300, G - 82, 80, 22, fs=f.fs_s, rot=-18.4)
f.t('1 : 2.5', 742, G - 84, 80, 22, fs=f.fs_s, rot=21.8)

# piezometer tips
for name, x, h in (('P1', 50, 8), ('P2', 76, 8), ('P3', 100, 5), ('P4', 108, -6)):
    cx, cy = P(x, h)
    f.ellipse(cx, cy, 11, 11, fill='#ffffff', stroke=INK, sw=1.6)
    f.t(name, cx + 9, cy - 11, 34, 22, fs=f.fs_s, bold=True, align='left', color='#ffffff' if name == 'P2' else INK)

# dimensions, with their extension lines
ext = dict(color='#6b7280', sw=0.9)
for x in (72, 80):
    f.line((P(x, 24)[0], P(x, 24)[1] - 6), (P(x, 24)[0], P(x, 24)[1] - 50), **ext)
f.measure((P(72, 24)[0], P(72, 24)[1] - 42), (P(80, 24)[0], P(80, 24)[1] - 42), '8 m')
f.line((P(80, 24)[0] + 8, P(80, 24)[1]), (938, P(80, 24)[1]), **ext)
f.measure((928, P(0, 24)[1]), (928, G), '24 m')
for x in (0, 140):
    f.line((P(x, 0)[0], G + 114), (P(x, 0)[0], G + 146), **ext)
f.measure((P(0, 0)[0], G + 138), (P(140, 0)[0], G + 138), '140 m')
f.line((44, G + 140), (144, G + 140), color=INK, sw=2.4)
f.t('20 m', 64, G + 116, 60, 20, fs=f.fs_s)

f.table(956, G - 132, [70, 100], 25, [['Tip', 'Head (m)'], ['P1', '18.9'], ['P2', '13.4'], ['P3', '3.1'], ['P4', '5.2']],
        hue=1, fs=f.fs_s)

if __name__ == '__main__':
    f.save(out('ex_cross_section'), formats=('png',), dpi=180, history=False)
