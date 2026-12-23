"""Composition: process flow diagram.  Field: chemical engineering (a small biodiesel plant).
Look: black line work only, standard equipment symbols, numbered streams, equipment tags in one row, a stream table.
Invented plant; the stream table is illustrative and closes the mass balance."""
from _common import out
from p2d import Fig

f = Fig(journal='mdpi', width='double', H=486, layout='process flow', panel='none', palette='slate', font='arial', r=0,
        arrow='#1b1f24', arrow_w=1.6, end='block')
INK, Y = '#1b1f24', 150                         # line colour, centre line of the main stream
units = [('tank', 58, 84, 'T-101', 'Oil tank'), ('pump', 166, 40, 'P-101', 'Feed pump'),
         ('heat_exchanger', 272, 52, 'E-101', 'Preheater'), ('reactor', 392, 104, 'R-101', 'Reactor'),
         ('vessel', 522, 84, 'V-101', 'Settler'), ('vessel', 650, 84, 'V-102', 'Flash drum'),
         ('column', 788, 128, 'C-101', 'Wash column'), ('drier', 918, 64, 'D-101', 'Dryer'),
         ('tank', 1058, 84, 'T-103', 'Product tank')]
eq = {}
for name, cx, h, tag, label in units:
    b = f.icon(name, 0, 0, h=h, color=INK)                       # measure the symbol, then centre it on the stream
    f.items.pop()
    eq[tag] = f.icon(name, cx - b.w / 2, Y - h / 2, h=h, color=INK)
    f.t(tag, cx - 54, 286, 108, 20, fs=f.fs_s, bold=True)
    f.t(label, cx - 54, 305, 108, 20, fs=f.fs_s, color=f.mute)
f.line((24, 280), (f.W - 24, 280), color='#9aa1ab', sw=0.8)

main = ['T-101', 'P-101', 'E-101', 'R-101', 'V-101', 'V-102', 'C-101', 'D-101', 'T-103']
for a, b in zip(main, main[1:]):
    f.link(eq[a], eq[b], route='straight')

# feed of methanol and catalyst, and the recycle that returns to it
t102 = f.icon('tank', 0, 0, h=56, color=INK)
f.items.pop()
t102 = f.icon('tank', eq['R-101'].cx - t102.w / 2, 14, h=56, color=INK)
f.note('T-102', t102, 'left', 6, f.fs_s, color=INK, bold=True)
f.link(t102, eq['R-101'], route='straight', src='bottom', dst='top')
f.arrow((eq['V-102'].cx, eq['V-102'].y), (eq['V-102'].cx, 42), (t102.r, 42), dashed=True, label='methanol recycle',
        lpos=0.66, loff=(0, 13))
# side streams
f.arrow((eq['V-101'].cx, eq['V-101'].b), (eq['V-101'].cx, 256), label='Glycerol', lpos=1.0, loff=(46, -8), litalic=False)
f.arrow((eq['C-101'].cx, 24), (eq['C-101'].cx, eq['C-101'].y), color='#1f6fb2', label='Wash water', lpos=0.0,
        loff=(58, 10), litalic=False, lcolor='#1f6fb2')
f.arrow((eq['C-101'].cx, eq['C-101'].b), (eq['C-101'].cx, 256), color='#1f6fb2', label='Wastewater', lpos=1.0,
        loff=(56, -8), litalic=False, lcolor='#1f6fb2')
f.arrow((eq['D-101'].cx, eq['D-101'].y), (eq['D-101'].cx, 62), label='Vapour', lpos=1.0, loff=(40, 6), litalic=False)

# stream numbers sit just above the line they name
marks = {1: (112, Y), 3: (458, Y), 4: (586, Y), 7: (718, Y), 10: (852, Y), 11: (990, Y),
         2: (eq['R-101'].cx + 18, 84), 6: (486, 42), 5: (eq['V-101'].cx - 18, 232), 8: (eq['C-101'].cx - 18, 52),
         9: (eq['C-101'].cx - 18, 240), 12: (eq['D-101'].cx - 20, 88)}
for n, (x, y) in marks.items():
    on_h = y in (Y, 42)
    f.box(x - 15, (y - 28) if on_h else (y - 11), 30, 22, str(n), fill='#ffffff', stroke=INK, sw=1.0, fs=f.fs_s,
          shape='diamond', pad=0)

rows = [['Stream'] + [str(i) for i in range(1, 13)],
        ['Flow (kg/h)', 1000, 220, 1220, 1085, 135, 70, 1015, 200, 210, 1005, 990, 15],
        ['Temperature (°C)', 25, 30, 60, 55, 55, 65, 80, 50, 45, 45, 105, 105]]
f.table(40, 346, [190] + [72] * 12, 32, rows, hue=1, fs=f.fs_s)
f.t('Oil 1000 + methanol 220 = ester phase 1085 + glycerol 135', 40, 450, 620, 22, fs=f.fs_s, italic=True, align='left',
    color=f.mute, long_ok=True)

if __name__ == '__main__':
    f.save(out('ex_process_flow'), formats=('png',), dpi=180, history=False)
