"""Composition: one cell drawn as a signal diagram.  Field: machine learning (the long short-term memory cell).
Look: single column; a heavy line for the cell state, light lines for the gates, layers as small boxes, point-wise
operations as circles, the two state equations under the cell.
The standard cell with forget, input and output gates."""
from _common import out
from p2d import Fig, m

f = Fig(journal='ieee', width='single', H=412, layout='cell', panel='none', font='times', r=5,
        palette=['#0f766e', '#b45309', '#334155'], arrow='#1f2937', arrow_w=1.4, end='classic', node_stroke='hue')
INK, R = '#1f2937', 15
YS, YM, YG, YH = 84, 150, 214, 262               # cell state, the product below it, the gates, the input line
XF, XI, XA, XC, XO, XT = 150, 244, 290, 336, 420, 484

f.box(64, 36, 468, 270, fill='#f6f7f9', stroke='#9aa1ab', sw=1.4, r=18, role='deco')

# point-wise operations and layers
mul_f, add = f.op(XF, YS, '×', r=R), f.op(XA, YS, '+', r=R)
mul_i, mul_o = f.op(XA, YM, '×', r=R), f.op(XT, 196, '×', r=R)
gates = [f.box(x - 27, YG - 17, 54, 34, name, hue=hue) for x, name, hue in
         ((XF, 'σ', 0), (XI, 'σ', 0), (XC, 'tanh', 1), (XO, 'σ', 0))]
squash = f.box(XT - 28, 118, 56, 30, 'tanh', hue=1, r=15)

# cell state: the heavy line along the top
state = dict(sw=2.6)
f.arrow((14, YS), (XF - R, YS), **state)
f.arrow((XF + R, YS), (XA - R, YS), **state)
f.arrow((XA + R, YS), (578, YS), **state)
f.t(m(r'c_{t-1}'), 8, YS - 32, 54, 24)
f.t(m(r'c_t'), 540, YS - 32, 40, 24)

# previous output and new input run along the bottom and feed the four layers
f.line((14, YH), (XO, YH))
for x in (XF, XI, XC, XO):
    f.arrow((x, YH), (x, YG + 17))
for x in (XF, XI, XC, 104):
    f.dot(x, YH, r=3.2, color=INK)
f.arrow((104, 344), (104, YH))
f.t(m(r'h_{t-1}'), 8, YH - 30, 54, 24)
f.t(m(r'x_t'), 84, 346, 40, 24)
for x, name in ((XF, 'forget'), (XI, 'input'), (XC, 'candidate'), (XO, 'output')):
    f.t(name, x - 48, YH + 8, 96, 22, fs=f.fs_s, italic=True, color=f.mute)

# gates act on the state
f.arrow((XF, YG - 17), (XF, YS + R), label=m(r'f_t'), lpos=0.5, loff=(-16, 0))
f.arrow((XI, YG - 17), (XI, YM), (XA - R, YM), label=m(r'i_t'), lpos=0.22, loff=(-16, 0))
f.arrow((XC, YG - 17), (XC, YM), (XA + R, YM), label=m(r'\tilde{c}_t'), lpos=0.22, loff=(18, 0))
f.arrow((XA, YM - R), (XA, YS + R))
f.dot(XT, YS, r=3.2, color=INK)
f.arrow((XT, YS), (XT, squash.y))
f.arrow((XT, squash.b), (XT, 196 - R))
f.arrow((XO, YG - 17), (XO, 196), (XT - R, 196), label=m(r'o_t'), lpos=0.5, loff=(-2, -13))
f.arrow((XT, 196 + R), (XT, YH), (578, YH))
f.t(m(r'h_t'), 540, YH - 30, 40, 24)

f.t(m(r'c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t'), 176, 336, 380, 26, align='left', long_ok=True)
f.t(m(r'h_t = o_t \odot \tanh(c_t)'), 176, 368, 380, 26, align='left', long_ok=True)

if __name__ == '__main__':
    f.save(out('ex_lstm_cell'), formats=('png',), dpi=260, history=False)
