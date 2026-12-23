"""Composition: columns under a chevron ribbon.  Field: programme evaluation (a cycle-to-school programme).
Look: one colour per stage, items linked one by one from resource to result, assumptions and outside factors as chips.
Invented programme."""
from _common import out
from p2d import Fig, text_size

f = Fig(journal='tandf', width='double', H=474, layout='columns', panel='none', font='sans', r=5,
        palette=['#5c677d', '#33658a', '#2f8f9d', '#4f9d4a', '#d9902f', '#a23b3b'], arrow='#4b5563', arrow_w=1.3,
        end='block', node_stroke='hue')
X0, CW, GAP, IH = 16, 168, 24, 50
stages = ['Inputs', 'Activities', 'Outputs', 'Early outcomes', 'Later outcomes', 'Impact']
f.ribbon(X0, 14, 6 * CW + 5 * GAP, 46, stages)
cols = [
    [('Trained instructors', 92), ('Bicycle fleet', 158), ('City road data', 224), ('School partners', 290)],
    [('Skills training', 92), ('Bike loans, repairs', 158), ('Route mapping', 224), ('Parent briefings', 290)],
    [('6,200 pupils trained', 92), ('310 bikes loaned', 158), ('120 routes mapped', 224), ('2,900 parents', 290)],
    [('Riding confidence', 125), ('Route awareness', 224), ('Parental support', 290)],
    [('More cycling trips', 174), ('Fewer car drop-offs', 290)],
    [('Healthier pupils', 174), ('Safer school streets', 290)],
]
B = [[f.box(X0 + c * (CW + GAP), y, CW, IH, text, hue=c) for text, y in col] for c, col in enumerate(cols)]

for c in (0, 1):                                  # resources to activities to outputs, one to one
    for a, b in zip(B[c], B[c + 1]):
        f.link(a, b, route='straight')
f.link(B[2][0], B[3][0], dst=(0, 0.3))
f.link(B[2][1], B[3][0], dst=(0, 0.7))
f.link(B[2][2], B[3][1], route='straight')
f.link(B[2][3], B[3][2], route='straight')
f.link(B[3][0], B[4][0], dst=(0, 0.3))
f.link(B[3][1], B[4][0], dst=(0, 0.7))
f.link(B[3][2], B[4][1], route='straight')
f.link(B[4][0], B[5][0], route='straight')
f.link(B[4][1], B[5][1], route='straight')


def chips(y, title, items):
    """A named row of short conditions under the model."""
    f.t(title, X0, y, 150, 30, bold=True, align='left')
    x = X0 + 158
    for s in items:
        w = text_size(s, f.fs_s, f.lfont)[0] + 30
        f.pill(x, y, w, 30, s, kind='outline', fs=f.fs_s, sw=1.1)
        x += w + 10


f.line((X0, 364), (X0 + 6 * CW + 5 * GAP, 364), color='#9aa1ab', sw=0.9)
chips(380, 'Assumptions', ['Roads passable by bicycle', 'One staff contact per school', 'Helmets available'])
chips(424, 'Outside factors', ['Weather', 'Traffic policy', 'Fuel prices', 'School closures'])

if __name__ == '__main__':
    f.save(out('ex_logic_model'), formats=('png',), dpi=180, history=False)
