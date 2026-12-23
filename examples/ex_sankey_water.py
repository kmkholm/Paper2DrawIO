"""Composition: flow bands (Sankey).  Field: hydrology (annual water balance of an irrigated catchment).
Look: no boxes and no arrows; three columns of thin bars joined by bands whose thickness is the quantity, labels outside.
Invented catchment; the numbers are illustrative and balance to 1000 mm."""
from _common import out
from p2d import Fig, text_size

f = Fig(journal='wiley', width='double', H=592, layout='sankey', panel='none', font='arial',
        palette=['#2f6f9f', '#3fa7a3', '#7a5c99', '#5b8c3a', '#c58b2a', '#7d8590'])
K, BAR, TOP = 0.40, 20, 78                     # pixels per mm of water, bar width, top of the columns
X = (214, 524, 834)                            # left edge of the three columns
src = [('Rainfall', 620), ('Canal supply', 240), ('Groundwater', 140)]
use = [('Irrigated fields', 640), ('Rain-fed land', 280), ('Towns', 80)]
fate = [('Crop transpiration', 520), ('Soil evaporation', 170), ('River runoff', 150), ('Deep percolation', 110),
        ('Storage gain', 50)]
to_use = {(0, 0): 280, (0, 1): 280, (0, 2): 60, (1, 0): 220, (1, 2): 20, (2, 0): 140}
to_fate = {(0, 0): 420, (0, 1): 90, (0, 2): 50, (0, 3): 80, (1, 0): 100, (1, 1): 80, (1, 2): 50, (1, 3): 30, (1, 4): 20,
           (2, 2): 50, (2, 4): 30}


def column(nodes, total=464.0):
    """Top and height of each bar; the gaps are chosen so that every column has the same height."""
    gap = (total - sum(v for _, v in nodes) * K) / (len(nodes) - 1)
    y, pos = TOP, []
    for _, v in nodes:
        pos.append((y, v * K))
        y += v * K + gap
    return pos


def bands(flows, a, b, xa, xb, hue_of):
    """One band per flow, stacked in order down the right side of its source and the left side of its target."""
    out_y = [y for y, _ in a]
    in_y = [y for y, _ in b]
    for (i, j), v in sorted(flows.items()):
        h = v * K
        f.band(xa + BAR, out_y[i], out_y[i] + h, xb, in_y[j], in_y[j] + h, fill=f.hue(hue_of(i, j)).base, opacity=48)
        out_y[i] += h
        in_y[j] += h


A, B, C = column(src), column(use), column(fate)
bands(to_use, A, B, X[0], X[1], lambda i, j: i)
bands(to_fate, B, C, X[1], X[2], lambda i, j: 3 + i)

for k, ((name, v), (y, h)) in enumerate(zip(src, A)):
    f.box(X[0], y, BAR, h, fill=f.hue(k).base, stroke='none', r=0)
    f.t(name, X[0] - 180, y + h / 2 - 23, 170, 22, bold=True, align='right')
    f.t('%d mm' % v, X[0] - 180, y + h / 2 - 1, 170, 22, fs=f.fs_s, align='right', color=f.mute)
for k, ((name, v), (y, h)) in enumerate(zip(use, B)):
    f.box(X[1], y, BAR, h, fill=f.hue(3 + k).base, stroke='none', r=0)
    tw = text_size(name, f.fs, f.lfont, True)[0]
    f.t(name, X[1] + BAR + 8, y + h / 2 - 11, tw + 6, 22, bold=True, align='left')
    f.t('%d mm' % v, X[1] + BAR + 18 + tw, y + h / 2 - 11, 80, 22, fs=f.fs_s, align='left', color='#333333')
for (name, v), (y, h) in zip(fate, C):
    f.box(X[2], y, BAR, h, fill='#30353c', stroke='none', r=0)
    tw = text_size(name, f.fs, f.lfont, True)[0]
    f.t(name, X[2] + BAR + 8, y + h / 2 - 11, tw + 6, 22, bold=True, align='left')
    f.t('%d mm' % v, X[2] + BAR + 18 + tw, y + h / 2 - 11, 80, 22, fs=f.fs_s, align='left', color=f.mute)

for x, head in zip(X, ('Sources', 'Land use', 'Fate')):
    f.t(head, x - 60, 34, 140, 26, fs=f.fs_t, bold=True, color='#30353c')
# what leaves as vapour against what stays as liquid water
f.vbracket(C[0][0], C[1][0] + C[1][1], 1094, '69% vapour', side='right')
f.vbracket(C[2][0], C[4][0] + C[4][1], 1094, '31% liquid', side='right')
f.t('Band thickness is the annual depth of water; all values in mm per year.', 34, 562, 620, 22, fs=f.fs_s, italic=True,
    align='left', color=f.mute, long_ok=True)

if __name__ == '__main__':
    f.save(out('ex_sankey_water'), formats=('png',), dpi=180, history=False)
