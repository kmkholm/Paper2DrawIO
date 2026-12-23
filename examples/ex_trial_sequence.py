"""Composition: staircase along a time arrow.  Field: experimental psychology (events of one trial).
Look: single column; dark screens that show what the participant sees, names and durations beside them, one time arrow.
Invented experiment."""
from _common import out
from p2d import Fig

f = Fig(journal='frontiers', width='single', H=506, layout='staircase', panel='none', font='arial', r=2,
        palette=['#26282c', '#7bd88f', '#3f6fb5'], arrow='#26282c', arrow_w=1.6, end='block')
SCREEN, DX, DY, SW, SH = '#26282c', 58, 94, 140, 84
events = [('Fixation', '500 ms', '+'), ('Cue', '100 ms', '←'), ('Delay', '400–800 ms', '+'),
          ('Target', 'until response', 'H H S H H'), ('Feedback', '300 ms', 'Correct')]
for k, (name, dur, shown) in enumerate(events):
    x, y = 22 + k * DX, 22 + k * DY
    f.box(x, y, SW, SH, shown, fill=SCREEN, stroke='#000000', sw=1.0, bold=True,
          fc='#7bd88f' if shown == 'Correct' else '#ffffff', fs=f.pt(11) if len(shown) == 1 else f.fs)
    f.t(name, x + SW + 10, y + 18, 150, 22, bold=True, align='left')
    f.t(dur, x + SW + 10, y + 42, 150, 22, fs=f.fs_s, align='left', color=f.mute)

f.arrow((28, 152), (28 + 3.25 * DX, 152 + 3.25 * DY), sw=1.8, label='time', lpos=0.5, loff=(-30, 6))
# the two kinds of target, shown as the participant sees them
for k, (letters, kind) in enumerate((('H H H H H', 'congruent'), ('H H S H H', 'incongruent'))):
    b = f.box(424, 140 + k * 82, 132, 40, letters, fill=SCREEN, stroke='#000000', sw=1.0, bold=True, fc='#ffffff')
    f.note(kind, b, 'below', 3)
f.table(352, 22, [128, 66], 30, [['Valid cues', '75%'], ['Congruent', '50%'], ['Trials', '480']], header=False)

if __name__ == '__main__':
    f.save(out('ex_trial_sequence'), formats=('png',), dpi=260, history=False)
