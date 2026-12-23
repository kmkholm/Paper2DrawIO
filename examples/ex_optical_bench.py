"""Composition: bench layout.  Field: physics (a pump-probe measurement).
Look: beams as coloured lines that carry their own names, optics as small drawn elements, one inset with the signal.
Invented set-up of a common kind; the inset curve is computed in this script."""
import math
from _common import out
from p2d import Fig, m

f = Fig(journal='science', width='onehalf', H=404, layout='bench', panel='none', font='sans', r=3,
        palette=['#c1121f', '#2a6fdb', '#d98c0a', '#3a3f47'], arrow='#3a3f47', arrow_w=1.2, end='classic')
RED, BLUE, AMBER, STEEL = (f.hue(i).base for i in range(4))
TOP, MID = 66, 216                               # heights of the pump line and of the probe line
BSX, SX, DX = 236, 640, 276                      # beam splitter, sample, return path of the delay line


def beam(*pts, color=RED, head=False):
    f.arrow(*pts, color=color, sw=2.2, end='block' if head else 'none', size=5)


def mirror(cx, cy, slash):
    """Flat mirror at 45 degrees: slash=True draws '/', False draws a backslash."""
    d = 13
    f.line((cx - d, cy + d if slash else cy - d), (cx + d, cy - d if slash else cy + d), color=STEEL, sw=4.2)


# beams first, optics on top of them
beam((166, TOP), (BSX, TOP))
beam((BSX, TOP), (322, TOP))
beam((332, TOP), (SX, TOP), (SX, MID - 26), color=BLUE, head=True)
beam((SX, MID + 26), (SX, 292), color=BLUE)
beam((BSX, TOP), (BSX, 318), (DX, 318), (DX, MID), (356, MID))
beam((364, MID), (SX - 13, MID), color=AMBER, head=True)
beam((SX + 13, MID), (694, MID), color=AMBER, head=True)

laser = f.box(18, TOP - 26, 148, 52, 'Ti:sapphire', fill=STEEL, stroke='none', fc='#ffffff', bold=True)
f.table(18, TOP + 38, [86, 62], 26, [['Centre', '800 nm'], ['Pulse', '35 fs'], ['Rate', '1 kHz'], ['Energy', '3 mJ']],
        header=False, stroke='#9aa1ab')
f.box(BSX - 12, TOP - 12, 24, 24, fill='#ffffff', stroke=STEEL, sw=1.3, r=0)
f.line((BSX - 12, TOP - 12), (BSX + 12, TOP + 12), color=STEEL, sw=1.3)
f.t('BS', BSX - 20, TOP - 38, 40, 20, fs=f.fs_s)
f.box(322, TOP - 20, 10, 40, fill='#d9c8f0', stroke='#5b3f99', sw=1.3, r=0)
f.t('BBO', 304, TOP - 46, 46, 20, fs=f.fs_s)
f.ellipse(446, TOP, 10, 46, fill='#8a9099', stroke=STEEL, sw=1.3)
f.t('Chopper', 410, TOP - 50, 74, 20, fs=f.fs_s)
f.t('400 nm pump', 500, TOP + 8, 120, 20, fs=f.fs_s, color=BLUE, bold=True)
mirror(SX, TOP, False)
f.ellipse(SX, 132, 46, 10, fill='#cfe6f5', stroke='#2c6e91', sw=1.3)

# delay line: a corner reflector on a translation stage
f.box(BSX - 22, 296, DX - BSX + 44, 44, fill='#eceef1', stroke='#9aa1ab', sw=1.3, r=3, role='deco')
mirror(BSX, 318, False)
mirror(DX, 318, True)
f.arrow((BSX - 38, 300), (BSX - 38, 338), start='classic', end='classic', sw=1.3)
f.t(m(r'\Delta t'), BSX - 76, 308, 34, 22, fs=f.fs)
f.t('Delay stage', BSX - 44, 346, 128, 20, fs=f.fs_s)
mirror(DX, MID, True)
f.box(356, MID - 18, 8, 36, fill='#f3f0d7', stroke='#8a7a16', sw=1.3, r=0)
f.t('CaF₂', 336, MID - 44, 48, 20, fs=f.fs_s)
f.t('white-light probe', 380, MID + 8, 150, 20, fs=f.fs_s, color='#9a6200', bold=True)
f.ellipse(560, MID, 10, 46, fill='#cfe6f5', stroke='#2c6e91', sw=1.3)

f.box(SX - 13, MID - 26, 26, 52, fill='#fde9a9', stroke='#7a5c00', sw=1.4, r=2)
f.t('Sample', SX + 18, MID - 48, 70, 20, fs=f.fs_s, bold=True, align='left')
f.box(SX - 16, 292, 32, 8, fill=STEEL, stroke='none', r=0)
spec = f.box(694, MID - 28, 104, 56, 'Spectro-<br>meter', fill='#ffffff', stroke=STEEL, sw=1.4)

# inset: the transient signal against the delay
t = [i * 0.1 - 1.0 for i in range(110)]
sig = [0.0 if x < 0 else (1 - math.exp(-x / 0.12)) * (0.65 * math.exp(-x / 1.4) + 0.35 * math.exp(-x / 9.0)) for x in t]
f.axes(410, 286, 160, 78, xlabel='delay (ps)', ylabel=m(r'\Delta A'), sw=1.3)
f.curve(410, 286, 160, 78, sig, color=BLUE, sw=1.8, ymin=-0.05, ymax=1.0)

if __name__ == '__main__':
    f.save(out('ex_optical_bench'), formats=('png',), dpi=220, history=False)
