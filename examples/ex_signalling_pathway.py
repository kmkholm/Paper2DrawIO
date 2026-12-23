"""Composition: cell cartoon read from the membrane down to the nucleus.  Field: cell biology (the EGFR-RAS-ERK cascade).
Look: proteins as soft ellipses, phosphate marks, pointed arrows for activation and a bar for inhibition, no boxes.
The textbook pathway, drawn as an example."""
from _common import out
from p2d import Fig

f = Fig(journal='cell', width='onehalf', H=560, layout='cartoon', panel='none', font='arial', r=10,
        palette=['#3f6fb5', '#5a9a8b', '#7a5aa6', '#d98c0a', '#c0392b', '#6b7280'], arrow='#30353c', arrow_w=1.5,
        end='classic', node_stroke='hue')
INK = '#30353c'

# membrane and compartments
f.box(16, 96, f.W - 32, 14, fill='#f0dfbd', stroke='#b89a5e', sw=1.2, r=0, role='deco')
f.t('Plasma membrane', 560, 72, 180, 20, fs=f.fs_s, italic=True, align='right', color=f.mute)
f.ellipse(372, 476, 440, 148, fill='#f3effa', stroke='#7a5aa6', sw=1.6, dashed=True, role='deco')
f.t('Nucleus', 206, 498, 80, 20, fs=f.fs_s, italic=True, color='#5b3f8f')
f.t('Cytoplasm', 600, 150, 110, 20, fs=f.fs_s, italic=True, color=f.mute)

# receptor dimer with its ligand
for x in (150, 182):
    f.box(x, 44, 24, 112, fill=f.hue(0).soft, stroke=f.hue(0).deep, sw=1.4, r=10)
    f.ellipse(x + 12, 34, 22, 22, fill='#f4b942', stroke='#9a6200', sw=1.2)
f.t('EGF', 214, 22, 50, 22, fs=f.fs_s, align='left')
f.t('EGFR', 82, 56, 60, 22, bold=True, align='right')

GRB = f.ellipse(266, 172, 80, 36, 'GRB2', hue=1)
SOS = f.ellipse(340, 172, 68, 36, 'SOS', hue=1)
RAS = f.ellipse(446, 134, 78, 38, 'RAS', hue=3, bold=True)
RAF = f.ellipse(446, 214, 86, 40, 'RAF', hue=2)
MEK = f.ellipse(446, 290, 86, 40, 'MEK', hue=2)
ERK = f.ellipse(446, 366, 86, 40, 'ERK', hue=2)
PI3K = f.ellipse(170, 246, 84, 40, 'PI3K', hue=1)
AKT = f.ellipse(170, 322, 84, 40, 'AKT', hue=1)
ELK = f.ellipse(352, 462, 78, 36, 'ELK1', hue=3)
for b in (MEK, ERK, AKT, ELK):                    # phosphate marks
    f.op(b.r - 4, b.y + 4, 'P', r=10, kind='solid', hue=3, fs=f.fs_s)
f.t('GTP', RAS.r + 4, RAS.cy - 11, 44, 22, fs=f.fs_s, align='left', color='#9a6200')

f.arrow((206, 150), (GRB.x + 14, GRB.y + 4))
f.join(SOS, RAS)
f.chain([RAS, RAF, MEK, ERK], route='straight')
f.arrow((174, 156), (PI3K.cx, PI3K.y))
f.link(PI3K, AKT, route='straight')
f.arrow((ERK.cx - 14, ERK.b), (ELK.r - 10, ELK.y + 2))

# inhibition, transcription and the two outcomes
drug = f.box(590, 274, 150, 34, 'MEK inhibitor', fill='#fdecea', stroke='#c0392b', fc='#8e1f14', sw=1.4, r=4)
f.arrow(drug.left, (MEK.r + 6, MEK.cy), color='#c0392b', end='baseDash', size=13, sw=2.0)
gene = f.box(430, 468, 76, 28, 'FOS', fill='#ffffff', stroke=INK, sw=1.3, r=0, italic=True)
f.line((300, 482), (gene.x, 482), color=INK, sw=2.2)
f.line((gene.r, 482), (524, 482), color=INK, sw=2.2)
f.arrow((412, 482), (412, 452), (438, 452), sw=1.3, size=4.5)
grow = f.pill(610, 440, 132, 36, 'Proliferation', kind='solid', hue=4, fs=f.fs)
f.arrow((gene.r + 20, 482), (grow.x, grow.cy + 6))
live = f.pill(108, 392, 124, 36, 'Survival', kind='solid', hue=0, fs=f.fs)
f.link(AKT, live, route='straight')

if __name__ == '__main__':
    f.save(out('ex_signalling_pathway'), formats=('png',), dpi=220, history=False)
