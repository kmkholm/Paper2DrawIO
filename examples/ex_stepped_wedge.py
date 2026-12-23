"""Composition: design matrix.  Field: public health (a stepped-wedge cluster randomised trial).
Look: a grid of sequences by periods read by colour, the three states named inside the grid, time axis and counts below.
Invented trial."""
from _common import out
from p2d import Fig

f = Fig(journal='lancet', width='double', H=394, layout='matrix', panel='none', font='sans', r=0,
        palette=['#00716f', '#8cc9c5', '#e7eaee', '#30353c'], arrow='#30353c', arrow_w=1.4, end='block')
ON, ROLL, OFF, INK = '#00716f', '#8cc9c5', '#e7eaee', '#30353c'
X0, Y0, CW, CH, GAP = 220, 62, 148, 54, 4
periods = ['Baseline', 'Step 1', 'Step 2', 'Step 3', 'Step 4']

for j, name in enumerate(periods):
    f.t(name, X0 + j * CW, 26, CW - GAP, 24, bold=True)
for i in range(4):
    y = Y0 + i * CH
    f.t('Sequence %d' % (i + 1), 78, y + 5, 140, 22, bold=True, align='left')
    f.t('4 wards', 78, y + 26, 140, 20, fs=f.fs_s, align='left', color=f.mute)
    for j in range(5):
        state = 'off' if j <= i else ('roll' if j == i + 1 else 'on')
        text = {(3, 1): 'usual practice', (0, 3): 'programme'}.get((i, j), 'roll-in' if state == 'roll' else '')
        f.box(X0 + j * CW, y, CW - GAP, CH - GAP, text, fill={'off': OFF, 'roll': ROLL, 'on': ON}[state], stroke='none',
              fc='#ffffff' if state == 'on' else INK, bold=state == 'on', fs=f.fs_s if state == 'roll' else f.fs)
f.vbracket(Y0, Y0 + 4 * CH - GAP, 60, 'Random order', side='left')

# time axis under the grid, then what is measured in every period
ya = Y0 + 4 * CH + 18
f.arrow((X0, ya), (X0 + 5 * CW + 14, ya), sw=1.4)
for j in range(6):
    x = X0 + j * CW - (GAP if j == 5 else 0)
    f.line((x, ya - 5), (x, ya + 5), color=INK, sw=1.4)
    f.t(str(j * 8), x - 24, ya + 8, 48, 20, fs=f.fs_s, color=f.mute)
f.t('weeks', X0 + 5 * CW + 18, ya - 11, 46, 22, fs=f.fs_s, italic=True, align='left', color=f.mute)
yb = ya + 54
f.t('Audit round', 78, yb - 11, 140, 22, bold=True, align='left')
f.t('observations', 78, yb + 10, 140, 20, fs=f.fs_s, align='left', color=f.mute)
for j in range(5):
    cx = X0 + j * CW + (CW - GAP) / 2
    f.dot(cx - 34, yb, r=6, color=INK)
    f.t('1,920', cx - 22, yb - 11, 60, 22, align='left')

if __name__ == '__main__':
    f.save(out('ex_stepped_wedge'), formats=('png',), dpi=190, history=False)
