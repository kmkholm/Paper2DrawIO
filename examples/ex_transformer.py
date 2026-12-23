"""Composition: two rows, encoder above decoder, read from left to right.  Field: machine learning (the Transformer).
Look: flat sub-layer blocks, slim bars for the normalisation steps, residual paths as thin by-pass lines, a bracket for
the repeated layer, and marks computed from the definitions (positional encoding, causal mask).
The published base model: 6 layers, width 512, 8 heads, feed-forward width 2048, about 37,000 word pieces.
The sentence and the output scores are illustrative."""
import math
from _common import out
from p2d import Fig, union

f = Fig(journal='acm', width='double', H=540, layout='two rows', panel='none', font='sans', r=6,
        palette=['#2f6690', '#d08c2c', '#4b5563'], arrow='#1f2937', arrow_w=1.5, end='block', node_stroke='hue')
INK, SKIP = '#1f2937', '#6b7280'
ATT, FFN, NORM = 0, 1, 2
YE, YD, BH, BW = 150, 392, 70, 132               # centre lines of the two rows, block height and width
X1 = 386                                         # the three sub-layer columns and the bars that follow them
N1 = X1 + BW + 14
X2 = N1 + 14 + 22
N2 = X2 + BW + 14
X3 = N2 + 14 + 22
N3 = X3 + BW + 14
PX = 318                                         # where the positions are added


def sub(x, y, text, hue):
    return f.box(x, y - BH / 2, BW, BH, text, hue=hue)


def norm(x, y):
    return f.box(x, y - BH / 2, 14, BH, fill=f.hue(NORM).base, stroke='none', r=2)


def front(y, words, name, where):
    """Tokens, embedding and the point where the positions are added."""
    toks = f.tokens(24, y - 15, words, h=30)
    f.note(name, union(*toks), where, 6)
    emb = f.box(200, y - 24, 84, 48, 'Embed', fill='#ffffff', stroke=INK)
    plus = f.op(PX, y, '+', r=14)
    f.link(toks[-1], emb)
    f.link(emb, plus)
    return plus


def skip(x, bar, y, up):
    """Residual path: leaves the main line before a sub-layer and rejoins it at the bar after it."""
    d = -1 if up else 1
    f.dot(x, y, r=3, color=INK)
    f.arrow((x, y), (x, y + d * 49), (bar.cx, y + d * 49), (bar.cx, y + d * BH / 2), color=SKIP, sw=1.2, rounded=True,
            size=4.5)


# encoder
p = front(YE, ['The', 'cat', 'sat'], 'source', 'above')
sa, n1 = sub(X1, YE, 'Self-<br>attention', ATT), norm(N1, YE)
ff, n2 = sub(X2, YE, 'Feed-<br>forward', FFN), norm(N2, YE)
f.chain([p, sa, n1, ff, n2], route='straight')
skip(X1 - 14, n1, YE, True)
skip(X2 - 14, n2, YE, True)
f.bracket(X1 - 22, N2 + 22, YE - 66, 'Encoder layer × 6', side='top')
f.note('8 heads', sa, 'below', 5)
f.note('width 2048', ff, 'below', 5)

# decoder
q = front(YD, ['‹s›', 'Die', 'Katze'], 'target, shifted right', 'below')
ma, d1 = sub(X1, YD, 'Masked self-<br>attention', ATT), norm(N1, YD)
ca, d2 = sub(X2, YD, 'Cross-<br>attention', ATT), norm(N2, YD)
df, d3 = sub(X3, YD, 'Feed-<br>forward', FFN), norm(N3, YD)
lin = f.box(N3 + 48, YD - 24, 84, 48, 'Linear', fill='#ffffff', stroke=INK)
sm = f.box(lin.r + 24, YD - 24, 100, 48, 'Softmax', fill='#ffffff', stroke=INK)
f.chain([q, ma, d1, ca, d2, df, d3, lin, sm], route='straight')
for x, bar in ((X1 - 14, d1), (X2 - 14, d2), (X3 - 14, d3)):
    skip(x, bar, YD, False)
f.t('residual path', X1, YD + 52, BW, 20, fs=f.fs_s, color=SKIP, italic=True)
f.bracket(X1 - 22, N3 + 22, YD + 84, 'Decoder layer × 6', side='bottom')
f.leader('add and normalise', (d3.cx, YD - 28), (N3 + 34, YD - 72))
f.note('37,000 word pieces', union(lin, sm), 'below', 6, long_ok=True)

# what the encoder hands to every decoder layer
f.arrow((n2.r, YE), (N2 + 92, YE), (N2 + 92, 272), (ca.cx, 272), (ca.cx, YD - BH / 2))
f.t('memory', N2 + 100, 196, 80, 22, italic=True, align='left')
f.t('n × 512', N2 + 100, 218, 80, 20, fs=f.fs_s, align='left', color=f.mute)

# positions: sine and cosine of the position at wavelengths that grow along the vector
pe = [[(math.sin if i % 2 == 0 else math.cos)(pos / 10000 ** ((i - i % 2) / 32.0)) for i in range(32)] for pos in range(20)]
tile = f.heat(PX - 52, 238, 104, 64, pe, cmap_='rdbu', border=INK)
f.arrow((PX, tile.y), (PX, YE + 14), sw=1.3)
f.arrow((PX, tile.b), (PX, YD - 14), sw=1.3)
f.note('positional encoding', tile, 'left', 8)

# the mask that hides later positions from each position
mask = f.matrix(X1 + 8, 262, 5, 5, cell=15, values=[[1 if j <= i else 0 for j in range(5)] for i in range(5)],
                cmap_=['#ffffff', f.hue(ATT).base])
f.line((X1 + 45, 338), (X1 + 45, YD - BH / 2), color=SKIP, sw=1.2, dashed=True)
f.t('causal mask', X1 + 92, 288, 110, 22, fs=f.fs_s, align='left', color=f.mute)

# output: scores of the next word
f.arrow((sm.cx, sm.y), (sm.cx, 206))
bars = f.bars(sm.cx - 66, 104, 90, 90, [0.86, 0.08, 0.04], horizontal=True, labels=['saß', 'lag', 'war'], fmt='%.2f',
              colors=[f.hue(ATT).base, '#9aa7b4', '#9aa7b4'], track='#eceef1')
f.t('next word', sm.cx - 81, 74, 120, 22, bold=True)

if __name__ == '__main__':
    f.save(out('ex_transformer'), formats=('png',), dpi=180, history=False)
