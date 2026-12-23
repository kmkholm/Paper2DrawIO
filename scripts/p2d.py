# -*- coding: utf-8 -*-
"""p2d.py - Paper2DrawIO v3.  One-file library for journal-grade, fully editable draw.io figures in any field.

    from p2d import Fig, m
    f = Fig(journal='elsevier', width='double', H=560, layout='serpentine', panel='tab', palette='ocean', font='sans', r=8)
    with f.panel(20, 30, 520, 240, 'Encoder', hue=0) as p:
        a = f.cube(60, 100, 110, 110, hue=1, text=m('H_0'))
        b = f.box(230, 130, 90, 44, 'GAP')
        f.link(a, b)
    f.save('out/Figure1')          # .drawio + .pdf + .png, then prints the size line and the quality report

Nothing about the look is fixed.  Composition (LAYOUTS), container treatment (PANELS), palette (PALETTES or your own
list of colours), type (FONTS or your own pair), corners, connectors and panel letters are separate choices made for
each paper; propose() derives three different sets of them from the words of the paper, the venue and the looks of the
figures drawn before, and container() and raw() take any treatment that is in none of the lists.  The named STYLES
are recorded recipes and nothing more.  Journal size presets (JOURNALS), built-in vector icons (ICONS), data marks
drawn from real values (matrix, heat, curve, bars, scatter, tokens, doc, table), a linter that judges the figure at its
printed size, and a look history that stops two papers from sharing one look.
Standard library only; Pillow is optional (pictures, heat-maps, exact text widths).
Author: Dr. Mohammed Tawfik <kmkhol01@gmail.com>, ORCID 0000-0002-1227-387X.  MIT licence."""
from __future__ import annotations

import base64
import difflib
import html as _html
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from xml.sax.saxutils import escape as _xesc

try:
    from PIL import Image, ImageFont
except Exception:  # Pillow is optional
    Image = ImageFont = None

__version__ = '3.0.0'
MM = 6.6667            # canvas pixels per printed millimetre (1200 px = 180 mm)
PT_PER_MM = 72 / 25.4


def _say(*a):
    """print() that survives consoles without Unicode (Windows cp1252)."""
    s = ' '.join(str(x) for x in a)
    try:
        print(s)
    except UnicodeEncodeError:
        print(s.encode(sys.stdout.encoding or 'ascii', 'replace').decode(sys.stdout.encoding or 'ascii'))


# ------------------------------------------------------------------------------------------------ colour
def _rgb(c):
    c = c.lstrip('#')
    if len(c) == 3:
        c = ''.join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in rgb)


def mix(a, b, t):
    """Colour between a (t=0) and b (t=1)."""
    A, B = _rgb(a), _rgb(b)
    return _hex([A[i] + (B[i] - A[i]) * t for i in range(3)])


def tint(c, t=0.85):
    """Lighter colour: t is the share of white."""
    return mix(c, '#ffffff', t)


def shade(c, s=0.25):
    """Darker colour: s is the share of black."""
    return mix(c, '#000000', s)


def luminance(c):
    v = []
    for x in _rgb(c):
        x /= 255.0
        v.append(x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4)
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def ink_on(fill):
    """Black or white text, whichever reads better on this fill."""
    return '#ffffff' if contrast(fill, '#ffffff') >= contrast(fill, '#111111') else '#111111'


def readable(c, on='#ffffff', target=4.5):
    """Darken c until it can be used as text on a white (or given) background."""
    k = 0.0
    out = c
    while contrast(out, on) < target and k < 0.9:
        k += 0.06
        out = shade(c, k)
    return out


CMAPS = {
    'blues': ['#f7fbff', '#c6dbef', '#6baed6', '#2171b5', '#08306b'],
    'greens': ['#f7fcf5', '#c7e9c0', '#74c476', '#238b45', '#00441b'],
    'oranges': ['#fff5eb', '#fdd0a2', '#fd8d3c', '#d94801', '#7f2704'],
    'purples': ['#fcfbfd', '#dadaeb', '#9e9ac8', '#6a51a3', '#3f007d'],
    'reds': ['#fff5f0', '#fcbba1', '#fb6a4a', '#cb181d', '#67000d'],
    'greys': ['#ffffff', '#d9d9d9', '#969696', '#525252', '#000000'],
    'teal': ['#f0fbfa', '#b2e2de', '#5cbdb6', '#1c8f88', '#0b4f4b'],
    'viridis': ['#440154', '#3b528b', '#21918c', '#5ec962', '#fde725'],
    'magma': ['#000004', '#3b0f70', '#8c2981', '#de4968', '#fe9f6d', '#fcfdbf'],
    'cividis': ['#00224e', '#434e6c', '#7c7b78', '#bcaf6f', '#fee838'],
    'ylorrd': ['#ffffcc', '#fed976', '#fd8d3c', '#e31a1c', '#800026'],
    'ylgnbu': ['#ffffd9', '#c7e9b4', '#41b6c4', '#225ea8', '#081d58'],
    'rdbu': ['#b2182b', '#f4a582', '#f7f7f7', '#92c5de', '#2166ac'],
    'brbg': ['#8c510a', '#dfc27d', '#f5f5f5', '#80cdc1', '#01665e'],
    'cyan': ['#e0f7fa', '#80deea', '#26c6da', '#7e57c2'],
    'magenta': ['#fce4ec', '#f48fb1', '#ec407a', '#ad1457'],
    'yellow': ['#fffde7', '#fff176', '#fdd835', '#f9a825'],
    'lime': ['#f1f8e9', '#c5e1a5', '#8bc34a', '#558b2f'],
    'sand': ['#fff7dc', '#fde8b5', '#fbd88c', '#f2a93b', '#d96a0a'],
}


def cmap(name, v):
    """Colour of value v in [0, 1].  name: a CMAPS key, a list of hex stops, or one hex colour (pale-to-colour ramp)."""
    if isinstance(name, str) and name in CMAPS:
        stops = CMAPS[name]
    elif isinstance(name, (list, tuple)):
        stops = list(name)
    else:
        stops = [tint(name, 0.93), tint(name, 0.5), name]
    v = 0.0 if v != v else max(0.0, min(1.0, float(v)))
    k = v * (len(stops) - 1)
    i = min(int(k), len(stops) - 2)
    return mix(stops[i], stops[i + 1], k - i)


PALETTES = {
    'vivid': ['#2f6fb7', '#f2a93b', '#2fa84f', '#7b4fa3', '#d0021b', '#1e9be9', '#e6c700', '#555555'],
    'okabe': ['#0072B2', '#E69F00', '#009E73', '#CC79A7', '#D55E00', '#56B4E9', '#B8A800', '#333333'],
    'tol_bright': ['#4477AA', '#EE6677', '#228833', '#CCBB44', '#66CCEE', '#AA3377', '#777777'],
    'tol_muted': ['#332288', '#44AA99', '#CC6677', '#999933', '#88CCEE', '#117733', '#882255', '#AA4499'],
    'tol_vibrant': ['#0077BB', '#EE7733', '#009988', '#EE3377', '#33BBEE', '#CC3311', '#777777'],
    'npg': ['#3C5488', '#E64B35', '#00A087', '#F39B7F', '#4DBBD5', '#8491B4', '#91D1C2', '#7E6148'],
    'lancet': ['#00468B', '#ED0000', '#42B540', '#0099B4', '#925E9F', '#FDAF91', '#AD002A'],
    'jama': ['#374E55', '#DF8F44', '#00A1D5', '#B24745', '#79AF97', '#6A6599', '#80796B'],
    'nejm': ['#0072B5', '#BC3C29', '#E18727', '#20854E', '#7876B1', '#6F99AD', '#EE4C97'],
    'aaas': ['#3B4992', '#EE0000', '#008B45', '#631879', '#008280', '#BB0021', '#5F559B'],
    'jewel': ['#1f3a6e', '#128a8a', '#6b3fa0', '#c98a12', '#d1495b', '#2e8b57'],
    'drawio': ['#6C8EBF', '#82B366', '#D6B656', '#D79B00', '#9673A6', '#B85450', '#2E9E6B'],
    'ieee': ['#1f5fa8', '#c0392b', '#1e8449', '#d68910', '#6c3483', '#117a8b'],
    'earth': ['#8C510A', '#35978F', '#BF812D', '#01665E', '#C7522A', '#5E4FA2'],
    'ocean': ['#023E8A', '#0096C7', '#F4A261', '#E76F51', '#2A9D8F', '#264653'],
    'slate': ['#2b2d42', '#5c677d', '#8d99ae', '#d1495b', '#33415c', '#adb5bd'],
    'forest': ['#1b4332', '#40916c', '#bc6c25', '#606c38', '#9c6644', '#dda15e'],
    'sunset': ['#5f0f40', '#9a031e', '#fb8b24', '#e36414', '#0f4c5c', '#6a994e'],
    'tensor': ['#29b6f6', '#ec407a', '#fdd835', '#66bb6a', '#7e57c2', '#26a69a'],
}


class Hue:
    """One palette colour with its working tones."""

    def __init__(self, base):
        self.base = base
        self.pale = tint(base, 0.90)     # panel fill
        self.soft = tint(base, 0.74)     # node fill
        self.mid = tint(base, 0.42)
        self.deep = shade(base, 0.28)    # border
        self.text = readable(base)       # title colour on white or pale fills
        self.on = ink_on(base)           # text colour on the base colour


FONTS = {                 # name: (title font, label font)
    'times': ('Times New Roman', 'Times New Roman'),
    'serif_sans': ('Times New Roman', 'Helvetica'),
    'sans': ('Helvetica', 'Helvetica'),
    'arial': ('Arial', 'Arial'),
    'palatino': ('Palatino Linotype', 'Palatino Linotype'),
    'georgia_sans': ('Georgia', 'Arial'),
    'cambria': ('Cambria', 'Cambria'),
}

# Figure sizes in millimetres and type limits in points at final printed size.  Values marked "typical" in
# references/journals.md are working defaults; always confirm against the journal's current guide for authors.
JOURNALS = {
    'generic': dict(single=85, onehalf=130, double=180, max_h=230, min_pt=6, label_pt=7.5, small_pt=6.5, font='times',
                    letters='(a)'),
    'nature': dict(single=89, onehalf=120, double=183, max_h=170, min_pt=5, max_pt=7, label_pt=6.5, title_pt=7, small_pt=5.5,
                   letter_pt=8, min_line=0.25, font='sans', letters='a'),
    'scirep': dict(single=89, onehalf=120, double=183, max_h=230, min_pt=6, label_pt=7, min_line=1.0, font='sans', letters='a'),
    'science': dict(single=57, onehalf=121, double=184, max_h=230, min_pt=5, label_pt=7, letter_pt=10, min_line=0.5,
                    font='sans', letters='A'),
    'cell': dict(single=85, onehalf=114, double=174, max_h=200, min_pt=6, max_pt=8, label_pt=7, title_pt=8, min_line=0.5,
                 font='arial', letters='A'),
    'ieee': dict(single=88.9, onehalf=133, double=182, max_h=220, min_pt=8, label_pt=9, title_pt=10, small_pt=8, font='times',
                 letters='(a)'),
    'elsevier': dict(single=90, onehalf=140, double=190, max_h=240, min_pt=7, label_pt=7.5, min_line=0.1, font='times',
                     letters='(a)'),
    'springer': dict(single=84, onehalf=129, double=174, max_h=234, min_pt=8, label_pt=8.5, title_pt=10, small_pt=8,
                     min_line=0.3, font='sans', letters='a'),
    'wiley': dict(single=80, onehalf=110, double=180, max_h=230, min_pt=7, label_pt=7.5, font='arial', letters='(a)'),
    'plos': dict(single=132, onehalf=132, double=190.5, max_h=222.3, min_pt=8, max_pt=12, label_pt=8.5, title_pt=10,
                 small_pt=8, font='arial', letters='(A)'),
    'mdpi': dict(single=85, onehalf=130, double=170, max_h=230, min_pt=7, label_pt=7.5, font='palatino', letters='(a)'),
    'acm': dict(single=86.8, onehalf=139.7, double=177.8, max_h=230, min_pt=7, label_pt=7.5, font='times', letters='(a)'),
    'frontiers': dict(single=85, onehalf=130, double=180, max_h=230, min_pt=8, label_pt=8.5, title_pt=10, small_pt=8,
                      min_line=0.5, font='arial', letters='(A)'),
    'tandf': dict(single=84, onehalf=130, double=174, max_h=230, min_pt=7, label_pt=7.5, min_line=0.3, font='times',
                  letters='(a)'),
    'lncs': dict(single=122, onehalf=122, double=122, max_h=190, min_pt=6, label_pt=7.5, font='times', letters='(a)'),
    'lancet': dict(single=75, onehalf=120, double=154, max_h=230, min_pt=7, label_pt=7.5, font='sans', letters='A'),
    'thesis': dict(single=150, onehalf=150, double=150, max_h=220, min_pt=8, label_pt=9, title_pt=10.5, small_pt=8, font='times',
                   letters='(a)'),
}

STYLES = {
    'free': dict(panel='none', palette='okabe', font='times', arrow='#222222', arrow_w=1.6, r=6, node_stroke='#222222',
                 letters=None, title_align='left', op='outline', dim='#555555',
                 desc='Neutral base: set every design dimension yourself (panel=, palette=, font=, arrow=, r=, letters= ...).'),
    'blocks': dict(panel='block', palette='vivid', font='times', arrow='hue0', arrow_w=1.6, r=0, node_stroke='hue0',
                   letters=None, title_align='center', op='solid', dim='hue4',
                   desc='Flat colour block panels, 3-D feature cuboids, operator circles, dashed zoom panels, no legend.'),
    'tensor': dict(panel='grey', palette='tensor', font='times', arrow='#111111', arrow_w=1.6, r=18, node_stroke='#111111',
                   letters=None, title_align='left', op='outline', dim='#111111',
                   desc='Tensors drawn as gradient cell matrices, grey rounded block panels, x = + operators.'),
    'phases': dict(panel='pastel', palette='drawio', font='serif_sans', arrow='#7A1C1C', arrow_w=2.2, r=14,
                   node_stroke='#1a1a1a', letters=None, title_align='center', op='outline', dim='#7A1C1C',
                   desc='Phase frames, pastel sub-panels, icon boxes, maroon elbow arrows, cyan decision diamonds.'),
    'lanes': dict(panel='bracket', palette='okabe', font='times', arrow='#111111', arrow_w=1.6, r=6, node_stroke='#111111',
                  letters=None, title_align='center', op='outline', dim='#555555',
                  desc='White background, lanes marked by brackets, numbered step circles, icons, dashed legend.'),
    'titlebar': dict(panel='titlebar', palette='jewel', font='times', arrow='hue0', arrow_w=2.2, r=18, node_stroke='hue',
                     letters='A', title_align='left', op='outline', dim='#444444',
                     desc='White-tint panels with a solid coloured title bar and a lettered badge.'),
    'dashed': dict(panel='dashed', palette='tol_muted', font='times', arrow='hue0', arrow_w=1.8, r=18, node_stroke='hue',
                   letters='(A)', title_align='left', op='outline', dim='#444444',
                   desc='Dashed pastel panels with bold-italic titles, pills, token strips and a legend row.'),
    'cards': dict(panel='card', palette='okabe', font='times', arrow='#111111', arrow_w=1.8, r=8, node_stroke='#111111',
                  letters='(a)', title_align='left', op='outline', dim='#555555',
                  desc='Rounded cards with thick coloured borders, picture tiles, fat grey arrows between cards.'),
    'stageflow': dict(panel='band', palette='drawio', font='times', arrow='#333333', arrow_w=1.8, r=6, node_stroke='hue',
                      letters=None, title_align='left', op='outline', dim='#333333',
                      desc='Pastel stage bands with output labels on the arrows (the v2 look, kept for old figures).'),
    'clinical': dict(panel='none', palette='slate', font='sans', arrow='#111111', arrow_w=1.4, r=0, node_stroke='#111111',
                     letters=None, title_align='left', op='outline', dim='#111111',
                     desc='Participant-flow and study-design charts: plain boxes with n =, exclusion side boxes.'),
    'concept': dict(panel='none', palette='tol_muted', font='times', arrow='#222222', arrow_w=1.5, r=10,
                    node_stroke='hue', letters=None, title_align='center', op='outline', dim='#222222',
                    desc='Conceptual frameworks and path models: constructs, hypotheses, moderators, coefficients.'),
    'process': dict(panel='frame', palette='ieee', font='times', arrow='#111111', arrow_w=1.6, r=0, node_stroke='#111111',
                    letters=None, title_align='left', op='outline', dim='#111111',
                    desc='Engineering block diagrams, control loops, circuits and process flow with standard symbols.'),
    'nature': dict(panel='letter', palette='npg', font='sans', arrow='#333333', arrow_w=1.2, r=4, node_stroke='#333333',
                   letters='a', title_align='left', op='outline', dim='#333333',
                   desc='Multi-panel figure with bold lower-case panel letters, thin lines, sans-serif, restrained colour.'),
}

PANELS = ('block', 'grey', 'frame', 'pastel', 'titlebar', 'dashed', 'card', 'band', 'tab', 'ribbon', 'side', 'underline',
          'shadow', 'corner', 'bracket', 'letter', 'zoom', 'none')
# Every design dimension can be set on its own: Fig(style='free', panel='tab', palette='ocean', font='sans', r=10 ...)
DESIGN_KEYS = ('panel', 'arrow', 'arrow_w', 'r', 'node_stroke', 'letters', 'title_align', 'op', 'dim', 'end', 'node_sw')

LAYOUTS = {    # composition: (what it is, container treatments that suit it)
    'pipeline': ('one row of three to six parts read left to right',
                 ('titlebar', 'dashed', 'card', 'tab', 'block', 'shadow', 'underline')),
    'serpentine': ('two or three rows read as an S; the turn carries the main result',
                   ('block', 'dashed', 'titlebar', 'tab', 'pastel', 'corner')),
    'stacked': ('full-width sections from top to bottom: data, model, read-out, details',
                ('frame', 'letter', 'underline', 'grey', 'side', 'ribbon')),
    'tiers': ('horizontal bands, one per layer of a system, with links between the layers',
              ('side', 'band', 'pastel', 'block', 'tab')),
    'lanes': ('two parallel lanes with hand-offs: offline and online, training and use',
              ('bracket', 'side', 'underline', 'dashed')),
    'hub': ('one central part with satellites around it', ('none', 'card', 'shadow', 'corner')),
    'tower': ('a tall stack read upwards or downwards with an enlarged detail beside it',
              ('none', 'grey', 'zoom', 'frame')),
    'overview+zoom': ('a compact overview strip and enlarged panels of the new parts',
                      ('zoom', 'dashed', 'tab', 'ribbon', 'block')),
    'branches': ('parallel branches that split from one input and merge at a fusion point',
                 ('pastel', 'card', 'side', 'dashed', 'shadow')),
    'cycle': ('a closed loop: control loop, repeated round, improvement cycle', ('none', 'corner', 'frame')),
    'tree': ('a hierarchy or classification that grows from a root', ('none', 'underline')),
    'flowchart': ('a procedure or participant flow from top to bottom with side exits', ('none', 'side', 'bracket')),
    'model': ('constructs joined by hypothesised paths', ('none', 'corner')),
    'grid': ('equal cards, one per case, site, dataset or condition',
             ('shadow', 'card', 'tab', 'letter', 'titlebar')),
    'centre': ('one large picture or object in the middle with call-outs around it', ('none', 'corner', 'letter')),
    'timeline': ('phases or events along a time axis', ('none', 'underline', 'letter')),
    'matrix': ('rows by columns: methods by properties, sites by stages', ('none', 'frame', 'underline')),
}
CONTENT = {    # a word found in the paper: compositions worth considering, best first
    'encoder': ['pipeline', 'serpentine', 'tower'], 'decoder': ['stacked', 'serpentine'],
    'transformer': ['serpentine', 'tower', 'overview+zoom'], 'attention': ['overview+zoom', 'serpentine'],
    'segmentation': ['stacked', 'serpentine'], 'detection': ['pipeline', 'lanes', 'serpentine'],
    'fusion': ['branches', 'serpentine'], 'multimodal': ['branches', 'stacked'], 'multi-modal': ['branches', 'stacked'],
    'ensemble': ['branches', 'grid'], 'federated': ['hub', 'tiers', 'cycle'], 'client': ['hub', 'tiers'],
    'blockchain': ['lanes', 'tiers', 'flowchart'], 'ledger': ['lanes', 'flowchart'], 'iot': ['tiers', 'hub', 'lanes'],
    'edge': ['tiers', 'hub'], 'cloud': ['tiers', 'hub'], 'gateway': ['tiers', 'lanes'], 'architecture': ['tiers', 'stacked'],
    'protocol': ['lanes', 'timeline', 'flowchart'], 'attack': ['lanes', 'pipeline'], 'offline': ['lanes'],
    'online': ['lanes'], 'inference': ['lanes', 'pipeline'], 'deployment': ['lanes', 'tiers'],
    'trial': ['flowchart', 'timeline'], 'participants': ['flowchart', 'timeline'], 'patients': ['flowchart', 'grid'],
    'randomi': ['flowchart'], 'cohort': ['flowchart', 'timeline'], 'screening': ['flowchart'],
    'questionnaire': ['model', 'flowchart'], 'hypothes': ['model'], 'construct': ['model'], 'mediat': ['model'],
    'moderat': ['model'], 'structural equation': ['model'], 'framework': ['stacked', 'tiers', 'overview+zoom'],
    'taxonomy': ['tree', 'matrix'], 'review': ['tree', 'flowchart', 'matrix'], 'classification scheme': ['tree'],
    'control': ['cycle', 'pipeline'], 'feedback': ['cycle'], 'controller': ['cycle'], 'closed loop': ['cycle'],
    'circuit': ['pipeline', 'centre'], 'converter': ['pipeline', 'cycle'], 'reactor': ['pipeline', 'centre'],
    'process': ['pipeline', 'cycle', 'flowchart'], 'synthesis': ['pipeline', 'timeline'], 'treatment': ['pipeline', 'timeline'],
    'specimen': ['centre', 'grid'], 'microscop': ['grid', 'centre'], 'life cycle': ['cycle'], 'stages': ['timeline', 'pipeline'],
    'longitudinal': ['timeline'], 'weeks': ['timeline', 'flowchart'], 'phases': ['timeline', 'stacked'],
    'case study': ['grid', 'centre'], 'sites': ['grid', 'hub'], 'datasets': ['grid', 'stacked'],
    'benchmark': ['matrix', 'grid'], 'comparison': ['matrix', 'grid'], 'image': ['stacked', 'grid'],
    'corpus': ['pipeline', 'lanes'], 'annotation': ['pipeline', 'flowchart'], 'translation': ['pipeline', 'branches'],
    'speech': ['branches', 'tower'], 'signal': ['pipeline', 'tower'], 'time series': ['tower', 'overview+zoom'],
    'forecast': ['overview+zoom', 'pipeline'], 'graph': ['overview+zoom', 'hub'], 'robot': ['cycle', 'centre'],
    'supply chain': ['hub', 'timeline'], 'policy': ['model', 'tree'], 'curriculum': ['timeline', 'model'],
    'learning outcomes': ['model', 'matrix'], 'energy': ['tiers', 'cycle'], 'grid': ['tiers', 'hub'],
    'crop': ['centre', 'pipeline'], 'soil': ['centre', 'tiers'], 'water': ['cycle', 'pipeline'], 'climate': ['timeline', 'grid'],
}
MARKS = {      # words in the paper: the marks that show its data honestly
    'image|photo|scan|radiograph|micrograph|slide': 'picture tiles of real samples: img()',
    'tensor|embedding|attention|feature map|matrix': 'cell matrices, cuboids, slabs: matrix(), cube(), slabs()',
    'token|text|sentence|corpus|log|code|document|clause|message': 'token strips and document thumbnails: tokens(), doc()',
    'signal|time series|sensor|waveform|ecg|vibration|spectr': 'curve tiles drawn from real samples: axes(), curve()',
    'graph|topology|social network|knowledge graph': 'node-link drawing: graph()',
    'device|server|gateway|cloud|vehicle|plc|phone': 'vector icons inside white boxes: icon(), picture_box()',
    'patients|participants|respondents|students|records': 'boxes that state n =: stack(), box()',
    'construct|hypothes|latent|factor': 'ellipses and labelled paths: ellipse(), link(label=)',
    'probabilit|score|accuracy|rate|risk|loss': 'small read-outs with the real numbers: bars(), gradbar(), table()',
    'equation|transfer function|objective|constraint': 'equation chips: box(m(...)), tf()',
    'layer|tier|level': 'bands or tiers: panel(kind="side"), layers()',
    'taxonomy|categories|types of': 'tree or columns: tree(), taxonomy()',
    'schedule|timeline|follow-up|weeks|months': 'a time axis: timeline()',
}
VENUE_PALETTES = {'nature': ['npg', 'okabe', 'tol_muted'], 'science': ['aaas', 'okabe'], 'cell': ['npg', 'tol_bright'],
                  'lancet': ['lancet', 'jama', 'slate'], 'ieee': ['ieee', 'vivid', 'tol_vibrant', 'jewel'],
                  'elsevier': ['vivid', 'jewel', 'tol_vibrant', 'ocean'], 'springer': ['tol_bright', 'jewel', 'okabe'],
                  'plos': ['okabe', 'tol_bright'], 'mdpi': ['tol_vibrant', 'ocean', 'vivid'], 'acm': ['ieee', 'okabe', 'jewel'],
                  'frontiers': ['tol_bright', 'npg'], 'wiley': ['tol_muted', 'jewel'], 'tandf': ['tol_muted', 'slate', 'earth']}

VENUE_ALIAS = {      # publisher-level names only; a journal that is not recognised takes its publisher's preset
    'taylor': 'tandf', 'routledge': 'tandf', 'scientific reports': 'scirep', 'nature communications': 'nature',
    'springer nature': 'springer', 'biomed central': 'springer', 'lecture notes': 'lncs', 'dissertation': 'thesis',
    'cell press': 'cell', 'cell reports': 'cell', 'science advances': 'science', 'aaas': 'science',
    'public library of science': 'plos', 'association for computing': 'acm', 'institute of electrical': 'ieee',
    'sciencedirect': 'elsevier', 'multidisciplinary digital': 'mdpi', 'new england journal': 'lancet', 'nejm': 'lancet',
    'jama': 'lancet', 'bmj': 'lancet'}


def venue_key(venue):
    """JOURNALS key for a journal or publisher name ('IEEE Transactions on ...' -> 'ieee'); 'generic' if unknown."""
    v = (venue or '').lower().strip()
    if v in JOURNALS:
        return v
    for name in sorted(VENUE_ALIAS, key=len, reverse=True):
        if name in v:
            return VENUE_ALIAS[name]
    for k in JOURNALS:
        if k not in ('generic', 'science', 'cell') and re.search(r'\b%s\b' % re.escape(k), v):
            return k
    return 'generic'


SHAPES = {     # kind: draw.io style prefix
    'rect': 'rounded=0;', 'ellipse': 'ellipse;', 'diamond': 'rhombus;', 'triangle': 'triangle;',
    'cylinder': 'shape=cylinder3;boundedLbl=1;size=10;', 'datastore': 'shape=datastore;',
    'document': 'shape=document;boundedLbl=1;size=0.22;', 'note': 'shape=note;size=14;', 'cloud': 'ellipse;shape=cloud;',
    'actor': 'shape=actor;', 'person': 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;',
    'hexagon': 'shape=hexagon;perimeter=hexagonPerimeter2;size=0.2;', 'process': 'shape=process;size=0.08;',
    'parallelogram': 'shape=parallelogram;perimeter=parallelogramPerimeter;size=0.18;',
    'trapezoid': 'shape=trapezoid;perimeter=trapezoidPerimeter;size=0.2;', 'step': 'shape=step;perimeter=stepPerimeter;size=0.2;',
    'tape': 'shape=tape;size=0.25;', 'card': 'shape=card;size=14;', 'callout': 'shape=callout;size=14;position=0.5;',
    'delay': 'shape=delay;', 'display': 'shape=display;', 'manual_input': 'shape=manualInput;size=14;',
    'internal_storage': 'shape=internalStorage;', 'sum': 'shape=sumEllipse;perimeter=ellipsePerimeter;',
    'or': 'shape=orEllipse;perimeter=ellipsePerimeter;', 'cross': 'shape=cross;size=0.3;', 'star': 'shape=mxgraph.basic.star;',
    'layered': 'shape=mxgraph.basic.layered_rect;dx=8;', 'isocube': 'shape=mxgraph.basic.isocube;isoAngle=15;',
    'cone': 'shape=mxgraph.basic.cone2;dx=0.5;dy=0.9;', 'pyramid': 'shape=mxgraph.basic.pyramid;dx1=0.4;dx2=0.6;dy1=0.9;dy2=0.8;',
    'donut': 'shape=mxgraph.basic.donut;dx=10;', 'banner': 'shape=mxgraph.basic.banner;', 'tick': 'shape=mxgraph.basic.tick;',
    'x': 'shape=mxgraph.basic.x;', 'no': 'shape=mxgraph.basic.no_symbol;', 'flash': 'shape=mxgraph.basic.flash;',
    'drop': 'shape=mxgraph.basic.drop;', 'wave': 'shape=mxgraph.basic.wave2;dy=0.3;', 'octagon': 'shape=mxgraph.basic.octagon2;dx=10;',
    'terminator': 'shape=mxgraph.flowchart.terminator;', 'off_page': 'shape=offPageConnector;size=0.25;',
    'bracket': 'shape=curlyBracket;rounded=1;size=0.5;', 'arrow': 'shape=singleArrow;arrowWidth=0.46;arrowSize=0.5;',
    'double_arrow': 'shape=doubleArrow;arrowWidth=0.46;arrowSize=0.3;',
}

ICONS = {     # name: (group, draw.io stencil, width / height)
    'server': ('computing', 'networks.server', 0.9), 'pc': ('computing', 'networks.pc', 1.429),
    'laptop': ('computing', 'networks.laptop', 1.758), 'phone': ('computing', 'networks.mobile', 0.514),
    'tablet': ('computing', 'networks.tablet', 1.46), 'monitor': ('computing', 'networks.monitor', 1.26),
    'router': ('computing', 'networks.router', 3.448), 'switch': ('computing', 'networks.switch', 3.448),
    'firewall': ('computing', 'networks.firewall', 1.0), 'cloud': ('computing', 'networks.cloud', 1.899),
    'access_point': ('computing', 'networks.wireless_hub', 1.168), 'users': ('computing', 'networks.users', 0.892),
    'user': ('computing', 'networks.user_male', 0.4), 'user_f': ('computing', 'networks.user_female', 0.41),
    'storage': ('computing', 'networks.storage', 1.0), 'satellite': ('computing', 'networks.satellite', 1.0),
    'dish': ('computing', 'networks.satellite_dish', 0.874),
   
    'cctv': ('computing', 'networks.security_camera', 1.347), 'printer': ('computing', 'networks.printer', 1.0),
    'malware': ('computing', 'networks.virus', 1.087), 'web_server': ('computing', 'networks.web_server', 0.963),
    'mail_server': ('computing', 'networks.mail_server', 0.963),
    'proxy': ('computing', 'networks.proxy_server', 0.963),
    'load_balancer': ('computing', 'networks.load_balancer', 3.448), 'modem': ('computing', 'networks.modem', 3.448),
    'rack': ('computing', 'networks.rack', 0.5), 'lock': ('computing', 'networks.secured', 0.8),
    'unlock': ('computing', 'networks.unsecure', 0.8), 'biometric': ('computing', 'networks.biometric_reader', 0.58),
    'city': ('computing', 'networks.community', 0.965), 'terminal': ('computing', 'networks.terminal', 1.231),
    'supercomputer': ('computing', 'networks.supercomputer', 1.0),
    'mainframe': ('computing', 'networks.mainframe', 0.8), 'desktop': ('computing', 'networks.desktop_pc', 0.5),
    'bolt': ('computing', 'networks.comm_link', 0.3), 'usb': ('computing', 'networks.usb_stick', 0.431),
    'ups': ('computing', 'networks.ups_small', 0.7), 'hub': ('computing', 'networks.hub', 3.448),
    'nas': ('computing', 'networks.nas_filer', 2.941), 'projector': ('computing', 'networks.video_projector', 2.941),
    'scanner': ('computing', 'networks.scanner', 1.345), 'big_data': ('computing', 'networks2.big_data', 1.004),
    'encryption': ('computing', 'networks2.encryption', 1.425), 'lan': ('computing', 'networks2.lan', 1.432),
    'mobile_network': ('computing', 'networks2.mobile_network', 0.519),
    'threat': ('computing', 'networks2.threat', 1.109), 'vr': ('computing', 'networks2.vr', 2.222),
    'social': ('computing', 'networks2.social_media', 1.094), 'app': ('computing', 'networks2.application', 0.519),
    'internet': ('computing', 'networks2.internet', 1.253),
    'net_security': ('computing', 'networks2.network_security', 1.163),
    'data_mgmt': ('computing', 'networks2.data_management', 0.826),
    'gamepad': ('computing', 'networks2.gamepad', 1.362),
    'database': ('office', 'office.databases.database', 0.719),
    'db_server': ('office', 'office.servers.database_server', 0.773),
    'globe': ('office', 'office.concepts.globe_internet', 1.012), 'clock': ('office', 'office.concepts.clock', 1.001),
    'key': ('office', 'office.security.key_permissions', 0.474),
    'documents': ('office', 'office.concepts.documents', 0.861),
    'document': ('office', 'office.concepts.document', 0.841), 'folder': ('office', 'office.concepts.folder', 1.1),
    'email': ('office', 'office.concepts.email', 1.286), 'gear': ('office', 'office.concepts.settings', 1.001),
    'upload': ('office', 'office.concepts.upload', 0.865), 'download': ('office', 'office.concepts.download', 0.865),
    'search': ('office', 'office.concepts.search', 0.998),
    'calculator': ('office', 'office.concepts.calculator', 0.688), 'group': ('office', 'office.users.users', 1.049),
    'accounts': ('office', 'office.users.user_accounts', 1.0),
    'book': ('office', 'office.concepts.book_journal', 0.846), 'gauge': ('office', 'office.concepts.bandwidth', 1.0),
    'wrench': ('office', 'office.concepts.maintenance', 0.693),
    'topology': ('office', 'office.concepts.technical_diagram', 0.897),
    'play': ('office', 'office.concepts.video_play', 1.241), 'website': ('office', 'office.concepts.website', 1.204),
    'pencil': ('office', 'office.concepts.writing_pencil', 0.997), 'home': ('office', 'office.concepts.home', 1.013),
    'link': ('office', 'office.concepts.link', 2.904), 'checklist': ('office', 'office.concepts.properties', 1.015),
    'form': ('office', 'office.concepts.sign_up', 1.078),
    'verified': ('office', 'office.concepts.meets_requirements', 1.052),
    'node': ('office', 'office.concepts.node_generic', 0.88),
    'building': ('office', 'office.concepts.on_premises', 0.621),
    'phishing': ('office', 'office.concepts.phishing', 1.245), 'pin': ('office', 'office.concepts.pin', 0.542),
    'steps': ('office', 'office.concepts.walkthrough', 0.701),
    'microphone': ('office', 'office.devices.microphone', 1.442),
    'video': ('office', 'office.devices.video_camera', 2.091), 'webcam': ('office', 'office.devices.webcam', 0.807),
    'headset': ('office', 'office.devices.headset', 0.76), 'tv': ('office', 'office.devices.tv', 1.317),
    'certificate': ('office', 'office.security.certificate', 1.165),
    'award': ('office', 'office.security.token', 0.783),
    'credentials': ('office', 'office.security.credentials', 0.965),
    'policy': ('office', 'office.security.policy', 1.089),
    'secure_mail': ('office', 'office.security.secure_messaging', 1.197),
    'brick_wall': ('office', 'office.concepts.firewall', 1.105),
    'calendar': ('office', 'office.concepts.calendar', 1.076),
    'clipboard': ('office', 'office.concepts.clipboard', 0.771),
    'archive': ('office', 'office.concepts.archive', 0.63), 'script': ('office', 'office.concepts.script', 1.088),
    'tasks': ('office', 'office.concepts.tasks', 0.771), 'flask': ('office', 'office.concepts.lab', 0.941),
    'learn': ('office', 'office.concepts.learn', 0.982), 'license': ('office', 'office.concepts.license', 0.869),
    'integration': ('office', 'office.concepts.integration', 1.018),
    'credit_card': ('office', 'office.concepts.credit_card', 1.521),
    'contacts': ('office', 'office.concepts.contacts', 1.365), 'help': ('office', 'office.concepts.help', 1.0),
    'publish': ('office', 'office.concepts.publish', 1.188),
    'navigation': ('office', 'office.concepts.navigation', 1.315),
    'funnel': ('office', 'office.concepts.input_output_filter', 1.0),
    'web_services': ('office', 'office.concepts.web_services', 1.066),
    'sound': ('office', 'office.concepts.sound_file', 0.791),
    'shopping': ('office', 'office.concepts.marketplace_shopping_bag', 0.782),
    'backup': ('office', 'office.concepts.backup_online', 0.914),
    'remote': ('office', 'office.concepts.remote_access', 1.431),
    'best_practice': ('office', 'office.concepts.best_practices', 0.998),
    'hospital': ('health', 'signs.healthcare.hospital_1', 1.001),
    'cardiology': ('health', 'signs.healthcare.cardiology', 1.007),
    'heart': ('health', 'signs.healthcare.heart_1', 1.097), 'brain': ('health', 'signs.healthcare.brain', 1.155),
    'lungs': ('health', 'signs.healthcare.lungs', 0.915), 'kidney': ('health', 'signs.healthcare.kidney', 0.725),
    'eye': ('health', 'signs.healthcare.eye', 1.799), 'tooth': ('health', 'signs.healthcare.tooth', 0.791),
    'mri': ('health', 'signs.healthcare.mri', 1.053), 'ultrasound': ('health', 'signs.healthcare.ultrasound', 0.911),
    'genetics': ('health', 'signs.healthcare.genetics', 0.995),
    'pharmacy': ('health', 'signs.healthcare.pharmacy', 0.538),
    'surgery': ('health', 'signs.healthcare.surgery', 1.018),
    'first_aid': ('health', 'signs.healthcare.first_aid', 1.0),
    'icu': ('health', 'signs.healthcare.intensive_care', 0.998),
    'records': ('health', 'signs.healthcare.medical_records', 1.0),
    'wheelchair': ('health', 'signs.healthcare.wheelchair_accessible_1', 0.881),
    'mental_health': ('health', 'signs.healthcare.mental_health', 0.851),
    'vaccine': ('health', 'signs.healthcare.immunizations', 1.006),
    'infection': ('health', 'signs.healthcare.infectious_disease', 0.997),
    'nutrition': ('health', 'signs.healthcare.nutrition', 1.008),
    'physio': ('health', 'signs.healthcare.physical_therapy', 1.114),
    'oncology': ('health', 'signs.healthcare.oncology', 1.001),
    'neurology': ('health', 'signs.healthcare.neurology', 0.851),
    'diabetes': ('health', 'signs.healthcare.diabetes', 1.772),
    'skin': ('health', 'signs.healthcare.dermatology', 1.029),
    'mammogram': ('health', 'signs.healthcare.mammogram', 0.999),
    'inpatient': ('health', 'signs.healthcare.inpatient', 0.975),
    'outpatient': ('health', 'signs.healthcare.out_patient', 0.567),
    'anesthesia': ('health', 'signs.healthcare.anesthesia', 1.157),
    'health_edu': ('health', 'signs.healthcare.health_education', 0.996),
    'registration': ('health', 'signs.healthcare.registration', 0.973),
    'family': ('health', 'signs.healthcare.family_practice', 1.002),
    'cath_lab': ('health', 'signs.healthcare.cath_lab', 0.984),
    'internal_med': ('health', 'signs.healthcare.internal_medicine', 0.722),
    'social_services': ('health', 'signs.healthcare.social_services', 1.003),
    'lab': ('science', 'signs.science.laboratory', 1.001),
    'microscope': ('science', 'signs.science.microscope', 0.646),
    'magnet': ('science', 'signs.science.magnet', 0.747), 'atom': ('science', 'signs.science.nuclear_1', 1.122),
    'windmill': ('science', 'signs.science.windmill', 0.736), 'sun': ('science', 'signs.nature.sun_1', 1.001),
    'snow': ('science', 'signs.nature.snowflake', 0.881), 'earth': ('science', 'signs.nature.earth', 1.0),
    'leaf': ('science', 'signs.nature.maple_leaf', 0.901), 'moon': ('science', 'signs.nature.moon', 0.77),
    'tsunami': ('science', 'signs.nature.tsunami', 1.125), 'biohazard': ('science', 'signs.safety.biohazard', 1.087),
    'radiation': ('science', 'signs.safety.radiation', 1.089),
    'high_voltage': ('science', 'signs.safety.high_voltage_1', 0.503),
    'caution': ('science', 'signs.safety.caution', 0.998), 'prohibited': ('science', 'signs.safety.no', 1.0),
    'fragile': ('science', 'signs.safety.fragile', 0.745), 'man': ('people', 'signs.people.man_1', 0.376),
    'woman': ('people', 'signs.people.woman_1', 0.482), 'walking': ('people', 'signs.people.walking', 0.562),
    'baby': ('people', 'signs.people.baby_1', 0.753), 'worker': ('people', 'signs.people.construction', 0.893),
    'pedestrian': ('people', 'signs.people.pedestrian', 0.817),
    'waiting': ('people', 'signs.people.waiting_room_1', 0.767), 'running': ('people', 'signs.sports.running', 0.711),
    'exercise': ('people', 'signs.sports.exercise', 1.056),
    'binoculars': ('people', 'signs.sports.binoculars', 1.004), 'hiker': ('people', 'signs.sports.hiker', 0.644),
    'car': ('transport', 'signs.transportation.car_1', 1.117),
    'bus': ('transport', 'signs.transportation.bus_1', 1.004),
    'truck': ('transport', 'signs.transportation.truck_1', 1.946),
    'plane': ('transport', 'signs.transportation.airplane_1', 2.844),
    'train': ('transport', 'signs.transportation.train_1', 0.521),
    'ship': ('transport', 'signs.transportation.ship_2', 1.003),
    'tractor': ('transport', 'signs.transportation.tractor_1', 1.303),
    'helicopter': ('transport', 'signs.transportation.helicopter', 1.59),
    'ambulance': ('transport', 'signs.transportation.ambulance', 1.451),
    'bicycle': ('transport', 'signs.transportation.bicycle_1', 1.582),
    'forklift': ('transport', 'signs.transportation.forklift', 1.127),
    'fuel': ('transport', 'signs.transportation.gas_1', 0.642),
    'motorcycle': ('transport', 'signs.transportation.motorcycle', 1.482),
    'taxi': ('transport', 'signs.transportation.taxi', 1.045),
    'anchor': ('transport', 'signs.transportation.anchor_1', 0.935),
    'highway': ('transport', 'signs.transportation.highway', 0.699),
    'harbor': ('transport', 'signs.transportation.harbor', 1.087), 'bank': ('places', 'signs.travel.bank', 1.147),
    'museum': ('places', 'signs.travel.museum', 1.039), 'shop': ('places', 'signs.travel.shops', 1.034),
    'info': ('places', 'signs.travel.information_1', 1.002), 'hotel': ('places', 'signs.travel.hotel', 1.625),
    'euro': ('places', 'signs.travel.euro', 0.871), 'pound': ('places', 'signs.travel.pound', 0.699),
    'cashier': ('places', 'signs.travel.cashier', 0.999), 'customs': ('places', 'signs.travel.customs', 1.176),
    'restaurant': ('places', 'signs.food.restaurant_2', 0.506),
    'water': ('places', 'signs.food.drinking_water_1', 0.858), 'power': ('places', 'signs.tech.power', 0.93),
    'radio': ('places', 'signs.tech.radio', 1.766), 'ethernet': ('places', 'signs.tech.ethernet', 2.058),
    'washing': ('places', 'signs.tech.washing_machine', 0.772), 'cell': ('places', 'signs.tech.cell_phone', 0.482),
    'gear_o': ('outline', 'ios7.icons.settings', 1.0), 'mail_o': ('outline', 'ios7.icons.mail', 1.818),
    'camera_o': ('outline', 'ios7.icons.camera', 1.724), 'cloud_o': ('outline', 'ios7.icons.cloud', 1.899),
    'heart_o': ('outline', 'ios7.icons.heart', 1.121), 'user_o': ('outline', 'ios7.icons.user', 1.0),
    'clock_o': ('outline', 'ios7.icons.clock', 1.0), 'location': ('outline', 'ios7.icons.location', 0.793),
    'mic_o': ('outline', 'ios7.icons.microphone', 0.4), 'doc_o': ('outline', 'ios7.icons.document', 0.7),
    'docs_o': ('outline', 'ios7.icons.documents', 0.75), 'folder_o': ('outline', 'ios7.icons.folder', 1.538),
    'star': ('outline', 'ios7.icons.star', 1.111), 'bell': ('outline', 'ios7.icons.bell', 1.034),
    'battery': ('outline', 'ios7.icons.battery', 2.5), 'wifi': ('outline', 'ios7.icons.wifi', 1.414),
    'bluetooth': ('outline', 'ios7.icons.bluetooth', 0.521), 'home_o': ('outline', 'ios7.icons.home', 0.941),
    'globe_o': ('outline', 'ios7.icons.globe', 1.0), 'magnifier': ('outline', 'ios7.icons.looking_glass', 1.0),
    'trash': ('outline', 'ios7.icons.trashcan', 0.8), 'db_o': ('outline', 'ios7.icons.data', 0.828),
    'pie': ('outline', 'ios7.icons.pie_chart', 1.0), 'message': ('outline', 'ios7.icons.message', 1.538),
    'chat': ('outline', 'ios7.icons.chat', 1.667), 'flag': ('outline', 'ios7.icons.flag', 0.993),
    'edit': ('outline', 'ios7.icons.edit', 1.0), 'calendar_o': ('outline', 'ios7.icons.calendar', 1.0),
    'sliders': ('outline', 'ios7.icons.volume', 1.0), 'stopwatch': ('outline', 'ios7.icons.stopwatch', 0.957),
    'hand': ('outline', 'ios7.icons.privacy', 0.592), 'help_o': ('outline', 'ios7.icons.help', 1.0),
    'info_o': ('outline', 'ios7.icons.info', 1.0), 'glasses': ('outline', 'ios7.icons.glasses', 2.5),
    'tools_o': ('outline', 'ios7.icons.tools', 1.0), 'list': ('outline', 'ios7.icons.preferences', 1.25),
    'shuffle': ('outline', 'ios7.icons.shuffle', 1.429), 'book_o': ('outline', 'ios7.icons.book', 1.176),
    'box_o': ('outline', 'ios7.icons.box', 1.111), 'briefcase': ('outline', 'ios7.icons.briefcase', 1.493),
    'calculator_o': ('outline', 'ios7.icons.calculator', 0.8), 'cube_o': ('outline', 'ios7.icons.cube', 1.0),
    'eye_o': ('outline', 'ios7.icons.eye', 2.131), 'bulb': ('outline', 'ios7.icons.lightbulb', 0.769),
    'magnet_o': ('outline', 'ios7.icons.magnet', 0.8), 'map': ('outline', 'ios7.icons.map', 1.0),
    'monitor_o': ('outline', 'ios7.icons.monitor', 1.538), 'phone_o': ('outline', 'ios7.icons.smartphone', 0.6),
    'cart': ('outline', 'ios7.icons.shopping_cart', 1.176), 'sun_o': ('outline', 'ios7.icons.sun', 1.0),
    'trophy': ('outline', 'ios7.icons.trophy', 0.947), 'wallet': ('outline', 'ios7.icons.wallet', 1.25),
    'gauge_o': ('outline', 'ios7.icons.gauge', 1.029), 'card_o': ('outline', 'ios7.icons.credit_card', 2.0),
    'flash': ('outline', 'ios7.icons.flash', 0.6), 'alarm': ('outline', 'ios7.icons.alarm_clock', 0.89),
    'storage_o': ('outline', 'ios7.icons.storage', 2.857), 'controls': ('outline', 'ios7.icons.controls', 1.125),
    'pen': ('outline', 'ios7.icons.pen', 0.99), 'lock_o': ('outline', 'ios7.icons.locked', 0.8),
    'unlock_o': ('outline', 'ios7.icons.unlocked', 0.8), 'window': ('outline', 'ios7.icons.window', 1.0),
    'cup': ('outline', 'ios7.icons.cup', 0.941), 'umbrella': ('outline', 'ios7.icons.umbrella', 1.0),
    'share': ('outline', 'ios7.icons.share', 0.737), 'reload': ('outline', 'ios7.icons.reload', 0.889),
    'resistor': ('electrical', 'electrical.resistors.resistor_2', 5.0),
    'capacitor': ('electrical', 'electrical.capacitors.capacitor_1', 1.667),
    'inductor': ('electrical', 'electrical.inductors.inductor_3', 12.5),
    'dc_source': ('electrical', 'electrical.signal_sources.dc_source_3', 1.0),
    'ground': ('electrical', 'electrical.signal_sources.protective_earth', 1.25),
    'signal_ground': ('electrical', 'electrical.signal_sources.signal_ground', 1.5),
    'diode': ('electrical', 'electrical.diodes.diode', 1.667),
    'npn': ('electrical', 'electrical.transistors.npn_transistor_1', 0.909),
    'led': ('electrical', 'electrical.opto_electronics.led_2', 1.429),
    'solar_cell': ('electrical', 'electrical.opto_electronics.solar_cell', 1.429),
    'amplifier': ('electrical', 'electrical.abstract.amplifier', 1.111),
    'summing': ('electrical', 'electrical.abstract.summation_point', 1.0),
    'multiplier': ('electrical', 'electrical.abstract.multiplier', 1.0),
    'integrator': ('electrical', 'electrical.abstract.integrator', 1.0),
    'filter_el': ('electrical', 'electrical.abstract.filter', 1.13),
    'dac': ('electrical', 'electrical.abstract.dac', 1.522), 'sigma': ('electrical', 'electrical.abstract.sum', 1.0),
    'mux': ('electrical', 'electrical.abstract.mux', 0.667),
    'demux': ('electrical', 'electrical.abstract.demux', 0.667),
    'quantizer': ('electrical', 'electrical.abstract.quantizer', 1.13),
    'opamp': ('electrical', 'electrical.abstract.operational_amp_1', 1.089),
    'inverter': ('electrical', 'electrical.logic_gates.inverter_2', 1.667),
    'motor': ('electrical', 'electrical.electro-mechanical.motor_1', 1.667),
    'voltmeter': ('electrical', 'electrical.instruments.voltmeter', 1.0),
    'ammeter': ('electrical', 'electrical.instruments.ampermeter', 1.0),
    'oscilloscope': ('electrical', 'electrical.instruments.oscilloscope', 1.0),
    'signal_gen': ('electrical', 'electrical.instruments.signal_generator', 1.0),
    'battery_el': ('electrical', 'electrical.miscellaneous.monocell_battery', 1.667),
    'battery_pack': ('electrical', 'electrical.miscellaneous.multicell_battery', 1.667),
    'fuse': ('electrical', 'electrical.miscellaneous.fuse_2', 5.0),
    'lamp': ('electrical', 'electrical.miscellaneous.light_bulb', 1.2),
    'switch_el': ('electrical', 'electrical.electro-mechanical.simple_switch', 3.947),
    'aerial': ('electrical', 'electrical.radio.aerial_-_antenna_1', 0.8),
    'mic_el': ('electrical', 'electrical.radio.microphone_1', 1.0),
    'headphones': ('electrical', 'electrical.radio.headphones', 1.179),
    'sine': ('electrical', 'electrical.waveforms.sine_wave', 1.018),
    'square': ('electrical', 'electrical.waveforms.square_wave', 1.125),
    'pulse': ('electrical', 'electrical.waveforms.pulse_1', 1.0),
    'sawtooth': ('electrical', 'electrical.waveforms.sawtooth', 1.0),
    'step_wave': ('electrical', 'electrical.waveforms.step_1', 1.0),
    'mosfet': ('electrical', 'electrical.mosfets1.n-channel_mosfet_1', 0.909),
    'transformer': ('electrical', 'electrical.inductors.transformer_1', 1.067),
    'thermocouple': ('electrical', 'electrical.miscellaneous.thermocouple', 0.976),
    'thermistor': ('electrical', 'electrical.miscellaneous.thermistor_1', 1.667),
    'transducer': ('electrical', 'electrical.miscellaneous.transducer', 1.167),
    'crystal': ('electrical', 'electrical.miscellaneous.crystal_1', 2.5),
    'breaker': ('electrical', 'electrical.miscellaneous.circuit_breaker', 7.937),
    'loudspeaker': ('electrical', 'electrical.electro-mechanical.loudspeaker', 0.5),
    'comparator': ('electrical', 'electrical.op_amps.comparator', 1.613),
    'pump': ('process', 'pid.pumps.centrifugal_pump_1', 1.045), 'tank': ('process', 'pid.vessels.tank', 0.419),
    'heat_exchanger': ('process', 'pid.heat_exchangers.shell_and_tube_heat_exchanger_1', 1.0),
    'reactor': ('process', 'pid.vessels.reactor', 0.419),
    'vessel': ('process', 'pid.vessels.pressurized_vessel', 0.5),
    'silo': ('process', 'pid.vessels.tank_(conical_roof)', 1.111),
    'open_tank': ('process', 'pid.vessels.container,_tank,_cistern', 1.429),
    'compressor': ('process', 'pid.compressors.centrifugal_compressor', 1.045),
    'agitator': ('process', 'pid.agitators.agitator_(propeller)', 0.702),
    'column': ('process', 'pid.vessels.tower_with_packing', 0.144), 'tower': ('process', 'pid.vessels.tower', 0.144),
    'furnace': ('process', 'pid.vessels.furnace', 0.808), 'fan': ('process', 'pid.misc.fan', 1.0),
    'flare': ('process', 'pid.misc.gas_flare', 0.6), 'conveyor': ('process', 'pid.misc.conveyor', 3.333),
    'turbine': ('process', 'pid.engines.turbine', 0.7),
    'cyclone': ('process', 'pid.separators.separator_(cyclone)2', 0.667),
    'static_mixer': ('process', 'pid.mixers.in-line_static_mixer', 1.0),
    'crusher': ('process', 'pid.crushers_grinding.crusher_(hammer)', 1.667),
    'extruder': ('process', 'pid.shaping_machines.extruder_(screw)', 1.833),
    'cooling_tower': ('process', 'pid.misc.cooling_tower', 0.833),
    'gas_bottle': ('process', 'pid.vessels.gas_bottle', 0.368),
    'gate_valve': ('process', 'pid.valves.gate_valve', 1.633),
    'ball_valve': ('process', 'pid.valves.ball_valve', 1.633),
    'check_valve': ('process', 'pid.valves.check_valve_1', 1.589),
    'control_valve': ('process', 'pid.valves.pneumatic_operated', 1.241),
    'relief_valve': ('process', 'pid.valves.relief_prv', 0.678),
    'rotameter': ('process', 'pid.valves.rotameter', 1.25),
    'plate_exchanger': ('process', 'pid.heat_exchangers.heat_exchanger_(plate)', 3.333),
    'gear_pump': ('process', 'pid.pumps.gear_pump', 0.626), 'drier': ('process', 'pid.driers.drier', 0.714),
    'temp_indicator': ('process', 'pid.instruments.temperature_indicator', 1.0),
    'pfilter': ('process', 'pid.filters.filter', 1.0),
    'industrial_truck': ('process', 'pid.misc.industrial_truck', 6.0),
    'arrow_right': ('arrows', 'arrows.arrow_right', 1.393), 'arrow_left': ('arrows', 'arrows.arrow_left', 1.393),
    'arrow_up': ('arrows', 'arrows.arrow_up', 0.718), 'arrow_down': ('arrows', 'arrows.arrow_down', 0.718),
    'u_turn': ('arrows', 'arrows.u_turn_arrow', 0.99), 'circular_arrow': ('arrows', 'arrows.circular_arrow', 1.396),
    'chevron': ('arrows', 'arrows.chevron_arrow', 1.6), 'two_way': ('arrows', 'arrows.two_way_arrow_horizontal', 1.6),
    'bent_arrow': ('arrows', 'arrows.bent_right_arrow', 1.0), 'quad_arrow': ('arrows', 'arrows.quad_arrow', 1.0),
    'striped_arrow': ('arrows', 'arrows.striped_arrow', 1.393),
    'notched_arrow': ('arrows', 'arrows.right_notched_arrow', 1.379),
    'manual_op': ('flow', 'flowchart.manual_operation', 1.645),
    'multi_doc': ('flow', 'flowchart.multi-document', 1.46), 'stored': ('flow', 'flowchart.stored_data', 1.609),
    'prep': ('flow', 'flowchart.preparation', 1.619), 'merge': ('flow', 'flowchart.merge_or_storage', 1.562),
    'sort': ('flow', 'flowchart.sort', 1.0), 'extract': ('flow', 'flowchart.extract_or_measurement', 1.562),
    'direct_data': ('flow', 'flowchart.direct_data', 1.633),
    'predefined': ('flow', 'flowchart.predefined_process', 1.633),
    'paper_tape': ('flow', 'flowchart.paper_tape', 1.586), 'operator': ('flow', 'lean_mapping.operator', 1.167),
    'kaizen': ('flow', 'lean_mapping.kaizen_lightening_burst', 2.25), 'erp': ('flow', 'lean_mapping.mrp_erp', 0.714),
    'quality': ('flow', 'lean_mapping.quality_problem', 0.816), 'education': ('material', 'gmdl.education', 1.667),
    'health': ('material', 'gmdl.health', 1.138),
    'travel': ('material', 'gmdl.travel', 0.991),
    'dining': ('material', 'gmdl.dining', 0.605), 'family_g': ('material', 'gmdl.family', 1.099),
    'music': ('material', 'gmdl.music', 0.672),
    'sports': ('material', 'gmdl.sports', 0.938),
    'attractions': ('material', 'gmdl.attractions', 1.805),
}

_ICON_FAMILY = {      # stencil library prefix: (style template, default colour key)
    'networks.': 'fillColor={c};strokeColor=#ffffff;', 'networks2.': 'fillColor={c};strokeColor=#ffffff;',
    'office.': 'fillColor={c};strokeColor=none;', 'signs.': 'fillColor={c};strokeColor=none;',
    'gmdl.': 'fillColor={c};strokeColor=none;', 'arrows.': 'fillColor={c};strokeColor=none;',
    'ios7.': 'fillColor={f};strokeColor={c};strokeWidth=1.6;', 'electrical.': 'fillColor={f};strokeColor={c};strokeWidth=1.6;',
    'pid.': 'fillColor={f};strokeColor={c};strokeWidth=1.4;', 'flowchart.': 'fillColor={f};strokeColor={c};strokeWidth=1.4;',
    'lean_mapping.': 'fillColor={f};strokeColor={c};strokeWidth=1.4;',
}


# ------------------------------------------------------------------------------------------------ text
_GREEK = dict(alpha='α', beta='β', gamma='γ', delta='δ', epsilon='ε', varepsilon='ε', zeta='ζ', eta='η', theta='θ',
              iota='ι', kappa='κ', mu='μ', nu='ν', xi='ξ', pi='π', rho='ρ', sigma='σ', tau='τ', upsilon='υ', phi='φ',
              varphi='φ', chi='χ', psi='ψ', omega='ω', Gamma='Γ', Delta='Δ', Theta='Θ', Lambda='Λ', Xi='Ξ', Pi='Π',
              Sigma='Σ', Phi='Φ', Psi='Ψ', Omega='Ω')
_GREEK['lambda'] = 'λ'
_SYM = {'in': '∈', 'notin': '∉', 'times': '×', 'cdot': '·', 'odot': '⊙', 'oplus': '⊕', 'otimes': '⊗', 'sum': 'Σ', 'prod': 'Π',
        'rightarrow': '→', 'to': '→', 'leftarrow': '←', 'leftrightarrow': '↔', 'Rightarrow': '⇒', 'mapsto': '↦', 'leq': '≤',
        'le': '≤', 'geq': '≥', 'ge': '≥', 'neq': '≠', 'approx': '≈', 'equiv': '≡', 'propto': '∝', 'infty': '∞', 'partial': '∂',
        'nabla': '∇', 'pm': '±', 'cup': '∪', 'cap': '∩', 'subset': '⊂', 'subseteq': '⊆', 'forall': '∀', 'exists': '∃',
        'ell': 'ℓ', 'top': '⊤', 'sim': '∼', 'mid': '|', 'parallel': '∥', 'circ': '∘', 'ast': '∗', 'langle': '⟨', 'rangle': '⟩',
        'lVert': '‖', 'rVert': '‖', 'Vert': '‖', 'ldots': '…', 'dots': '…', 'cdots': '⋯', 'vdots': '⋮', 'int': '∫',
        'lceil': '⌈', 'rceil': '⌉', 'lfloor': '⌊', 'rfloor': '⌋', 'log': 'log', 'exp': 'exp', 'max': 'max', 'min': 'min',
        'arg': 'arg', 'softmax': 'softmax', 'tanh': 'tanh', 'sin': 'sin', 'cos': 'cos', 'quad': '  ', ',': ' ', ';': ' ',
        '|': '‖', '{': '{', '}': '}', '%': '%', '&': '&', '_': '_'}
_BB = dict(R='ℝ', N='ℕ', Z='ℤ', C='ℂ', Q='ℚ', E='𝔼', P='ℙ')
_ACCENT = dict(hat='\u0302', bar='\u0304', tilde='\u0303', vec='\u20d7', dot='\u0307')


def m(tex):
    """Small LaTeX-to-label converter: m(r'X \\in \\mathbb{R}^{L \\times d}') -> italic letters, sub/superscripts, symbols."""
    s, n = tex, len(tex)

    def arg(i):
        while i < n and s[i] == ' ':
            i += 1
        if i < n and s[i] == '{':
            depth, j = 1, i + 1
            while j < n and depth:
                depth += (s[j] == '{') - (s[j] == '}')
                j += 1
            return s[i + 1:j - 1], j
        if i < n and s[i] == '\\':
            j = i + 1
            while j < n and s[j].isalpha():
                j += 1
            return s[i:max(j, i + 2)], max(j, i + 2)
        return (s[i], i + 1) if i < n else ('', i)

    out, i = [], 0
    while i < n:
        ch = s[i]
        if ch == '\\':
            j = i + 1
            while j < n and s[j].isalpha():
                j += 1
            name = s[i + 1:j] if j > i + 1 else s[i + 1:i + 2]
            i = j if j > i + 1 else i + 2
            if name == 'mathbb':
                a, i = arg(i)
                out.append(_BB.get(a, a))
            elif name in ('mathbf', 'bm', 'boldsymbol'):
                a, i = arg(i)
                out.append('<b>%s</b>' % m(a))
            elif name in ('mathrm', 'text', 'operatorname', 'mathsf', 'textrm'):
                a, i = arg(i)
                out.append(_html.escape(a))
            elif name in ('mathcal', 'mathit'):
                a, i = arg(i)
                out.append('<i>%s</i>' % _html.escape(a))
            elif name in _ACCENT:
                a, i = arg(i)
                out.append('<i>%s%s</i>' % (_html.escape(a), _ACCENT[name]) if len(a) == 1 else m(a) + _ACCENT[name])
            elif name == 'frac':
                a, i = arg(i)
                b, i = arg(i)
                out.append('%s/%s' % (m(a), m(b)))
            elif name == 'sqrt':
                a, i = arg(i)
                out.append('√(%s)' % m(a) if len(a) > 1 else '√' + m(a))
            elif name in ('left', 'right', 'big', 'Big', 'displaystyle'):
                pass
            elif name in _GREEK:
                g = _GREEK[name]
                out.append(g if name[0].isupper() else '<i>%s</i>' % g)
            elif name in _SYM:
                out.append(_SYM[name])
            else:
                out.append(name)
        elif ch in '_^':
            a, i = arg(i + 1)
            out.append('<%s>%s</%s>' % (('sub', m(a), 'sub') if ch == '_' else ('sup', m(a), 'sup')))
        elif ch.isalpha():
            j = i
            while j < n and s[j].isalpha():
                j += 1
            out.append('<i>%s</i>' % s[i:j])
            i = j
        elif ch in '{}':
            i += 1
        elif ch == '-':
            out.append('−')
            i += 1
        elif ch == '<':
            out.append('&lt;')
            i += 1
        elif ch == '>':
            out.append('&gt;')
            i += 1
        elif ch == '~':
            out.append(' ')
            i += 1
        else:
            out.append(ch)
            i += 1
    return ''.join(out)


def _plain(s):
    s = re.sub(r'<br\s*/?>', '\n', str(s), flags=re.I)
    s = re.sub(r'</(div|p)>', '\n', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    return _html.unescape(s)


_FONT_CACHE = {}
_SERIF = (('times.ttf', 'Times New Roman.ttf', 'LiberationSerif-Regular.ttf', 'DejaVuSerif.ttf'),
          ('timesbd.ttf', 'Times New Roman Bold.ttf', 'LiberationSerif-Bold.ttf', 'DejaVuSerif-Bold.ttf'))
_SANS = (('arial.ttf', 'Arial.ttf', 'LiberationSans-Regular.ttf', 'DejaVuSans.ttf'),
         ('arialbd.ttf', 'Arial Bold.ttf', 'LiberationSans-Bold.ttf', 'DejaVuSans-Bold.ttf'))


def _is_sans(family):
    return any(k in family.lower() for k in ('helvet', 'arial', 'sans', 'verdana', 'calibri', 'courier', 'consol', 'mono'))


def _line_w(text, fs, family, bold=False):
    """Width of one line of text in canvas pixels."""
    sans = _is_sans(family)
    key = (sans, bool(bold))
    if key not in _FONT_CACHE:
        font = None
        if ImageFont is not None:
            for name in (_SANS if sans else _SERIF)[1 if bold else 0]:
                try:
                    font = ImageFont.truetype(name, 100)
                    break
                except Exception:
                    continue
        _FONT_CACHE[key] = font
    font = _FONT_CACHE[key]
    fam = family.lower()
    wide = next((v for k, v in (('georgia', 1.14), ('palatino', 1.07), ('cambria', 1.04), ('verdana', 1.16),
                                ('courier', 1.2), ('consol', 1.1)) if k in fam), 1.0)
    if font is not None:
        try:
            return font.getlength(text) * fs / 100.0 * wide
        except Exception:
            pass
    return len(text) * fs * (0.53 if sans else 0.47) * (1.07 if bold else 1.0) * wide


def text_size(s, fs, family='Times New Roman', bold=False, wrap=None):
    """(width, height, lines) of a label; wrap = box width for wrapped text."""
    lines, widest, count = _plain(s).split('\n'), 0.0, 0
    for ln in lines:
        if wrap is None:
            widest = max(widest, _line_w(ln, fs, family, bold))
            count += 1
            continue
        cur = ''
        for word in ln.split(' '):
            trial = (cur + ' ' + word).strip()
            if cur and _line_w(trial, fs, family, bold) > wrap:
                widest = max(widest, _line_w(cur, fs, family, bold))
                count += 1
                cur = word
            else:
                cur = trial
        widest = max(widest, _line_w(cur, fs, family, bold))
        count += 1
    return widest, count * fs * 1.2, count


# ------------------------------------------------------------------------------------------------ geometry handle
class Box:
    """Rectangle returned by every drawing call.  Use it for anchors (a.right, a.top ...) and as  `with panel:`  scope."""

    def __init__(self, fig, x, y, w, h, id=None):
        self.fig, self.x, self.y, self.w, self.h, self.id = fig, float(x), float(y), float(w), float(h), id
        self.inner = self

    r = property(lambda s: s.x + s.w)
    b = property(lambda s: s.y + s.h)
    cx = property(lambda s: s.x + s.w / 2)
    cy = property(lambda s: s.y + s.h / 2)
    c = property(lambda s: (s.cx, s.cy))
    left = property(lambda s: (s.x, s.cy))
    right = property(lambda s: (s.r, s.cy))
    top = property(lambda s: (s.cx, s.y))
    bottom = property(lambda s: (s.cx, s.b))
    tl = property(lambda s: (s.x, s.y))
    tr = property(lambda s: (s.r, s.y))
    bl = property(lambda s: (s.x, s.b))
    br = property(lambda s: (s.r, s.b))

    def at(self, fx, fy):
        return (self.x + fx * self.w, self.y + fy * self.h)

    def pad(self, d):
        return Box(self.fig, self.x + d, self.y + d, self.w - 2 * d, self.h - 2 * d)

    def cols(self, n, gap=12, pad=0):
        """n equal column rectangles inside this box."""
        w = (self.w - 2 * pad - gap * (n - 1)) / n
        return [Box(self.fig, self.x + pad + i * (w + gap), self.y + pad, w, self.h - 2 * pad) for i in range(n)]

    def rows(self, n, gap=12, pad=0):
        h = (self.h - 2 * pad - gap * (n - 1)) / n
        return [Box(self.fig, self.x + pad, self.y + pad + i * (h + gap), self.w - 2 * pad, h) for i in range(n)]

    def __iter__(self):
        return iter((self.x, self.y, self.w, self.h))

    def __enter__(self):
        self.fig._pstack.append(self)
        return self

    def __exit__(self, *a):
        self.fig._pstack.pop()

    def __repr__(self):
        return 'Box(%.0f, %.0f, %.0f, %.0f)' % (self.x, self.y, self.w, self.h)


def union(*boxes):
    """Smallest Box that holds all the given boxes."""
    boxes = [b for b in boxes if b is not None]
    x, y = min(b.x for b in boxes), min(b.y for b in boxes)
    return Box(boxes[0].fig, x, y, max(b.r for b in boxes) - x, max(b.b for b in boxes) - y)


def _pt(p, default='c'):
    """Point from a Box (by anchor name) or an (x, y) pair."""
    if isinstance(p, Box):
        return getattr(p, default) if isinstance(default, str) else p.at(*default)
    return (float(p[0]), float(p[1]))


# ------------------------------------------------------------------------------------------------ figure
class Fig:
    """A figure.  style = a STYLES key; journal = a JOURNALS key; width = 'single' | 'onehalf' | 'double' | mm.

    The canvas is W = width_mm x 6.667 pixels unless W is given, so a default label (7.5 pt) and a default title (9 pt)
    print at a legal size.  Sizes passed as fs= are canvas pixels; f.pt(8) gives the pixel size that prints at 8 pt.
    """

    def __init__(self, W=None, H=600, style=None, palette=None, font=None, journal='generic', width='double',
                 name='Figure', label_pt=None, title_pt=None, small_pt=None, layout=None, bg='#ffffff', **variant):
        style = style or 'free'
        if style not in STYLES:
            raise ValueError('style %r not in %s' % (style, sorted(STYLES)))
        bad = [k for k in variant if k not in DESIGN_KEYS]
        if bad:
            raise TypeError('unknown design key(s) %s; allowed: %s' % (bad, ', '.join(DESIGN_KEYS)))
        self.style, self.S = style, dict(STYLES[style])
        self.S.update(variant)
        self._given = set(variant)
        self.layout = layout or 'free'
        journal = venue_key(journal)
        self.J = dict(JOURNALS[journal])
        self.journal = journal
        self.print_mm = float(self.J[width]) if isinstance(width, str) else float(width)
        self.W = int(W or round(self.print_mm * MM))
        self.H = int(H)
        self.k = self.print_mm * PT_PER_MM / self.W          # printed points per canvas pixel
        if isinstance(palette, (list, tuple)):               # your own colours
            self.palette_name, colours = 'custom-' + ''.join(c.lstrip('#')[:2] for c in palette[:4]), list(palette)
        else:
            self.palette_name = palette or self.S['palette']
            colours = PALETTES[self.palette_name]
        self.hues = [Hue(c) for c in colours]
        if isinstance(font, (list, tuple)):                  # (title font, label font)
            self.font_name, (self.tfont, self.lfont) = 'custom', font
        else:
            self.font_name = font or (self.J['font'] if style == 'free' else self.S['font'])
            self.tfont, self.lfont = FONTS[self.font_name]
        label_pt = label_pt or self.J.get('label_pt', 7.5)
        title_pt = title_pt or self.J.get('title_pt', min(label_pt + 1.5, self.J.get('max_pt', 99)))
        small_pt = small_pt or self.J.get('small_pt', max(self.J.get('min_pt', 7), label_pt - 1.0))
        self.fs, self.fs_t, self.fs_s = self.pt(label_pt), self.pt(title_pt), self.pt(small_pt)
        self.name, self.items, self._n, self._pstack, self._grp, self._letter = name, [], 1, [], 0, 0
        self._flipped = set()
        self.bg = bg
        dark = luminance(bg) < 0.25
        self.ink, self.mute = ('#f3f4f6', '#c3c8d0') if dark else ('#111111', '#555555')
        if dark:
            for key in ('arrow', 'node_stroke', 'dim'):
                v = self.S[key]
                if isinstance(v, str) and v.startswith('#') and luminance(v) < 0.25:
                    self.S[key] = '#e5e7eb'
        floor = self.J.get('min_line', 0.25) / self.k         # thinnest legal line, in canvas pixels
        self.arrow_c = self._c(self.S['arrow'])
        self.arrow_w = max(self.S['arrow_w'], round(floor, 1))
        self.S['node_sw'] = max(self.S.get('node_sw', 1.3), round(floor, 1))
        self.dim_c = self._c(self.S['dim'])

    # ------------------------------------------------------------------ helpers
    def pt(self, points):
        """Canvas pixel size that prints at this many points."""
        return round(points / self.k, 1)

    def hue(self, h):
        """Hue from an index into the palette, a hex colour, a Hue, or None (neutral grey)."""
        if isinstance(h, Hue):
            return h
        if h is None:
            return Hue('#8a8f98')
        if isinstance(h, int):
            return self.hues[h % len(self.hues)]
        return Hue(h)

    def _c(self, spec, hue=None):
        if spec is None:
            return None
        if spec == 'hue':
            return (self.hue(hue).deep if hue is not None else self.ink)
        if isinstance(spec, str) and spec.startswith('hue'):
            return self.hues[int(spec[3:]) % len(self.hues)].base
        return spec

    def _id(self):
        self._n += 1
        return 'p%d' % self._n

    def group(self):
        """New group number: parts drawn by one primitive share it, so the linter treats them as one object."""
        self._grp += 1
        return self._grp

    def _v(self, value, style, x, y, w, h, role='node', fs=None, z=0, grp=None, fill=None, font=None, bold=False,
           long_ok=False, fc=None, title=None):
        it = dict(kind='v', id=self._id(), value=value or '', style=style, x=float(x), y=float(y), w=float(w), h=float(h),
                  parent=self._pstack[-1].id if self._pstack else '1', z=z, role=role, fs=fs, grp=grp, fill=fill,
                  font=font or self.lfont, bold=bold, long_ok=long_ok, fc=fc, title=title)
        self.items.append(it)
        return Box(self, x, y, w, h, it['id'])

    def _e(self, pts, style, src=None, dst=None, z=1, sx=None, dx=None, sw=1.5, grp=None, head=True):
        pts = [(float(a), float(b)) for a, b in pts]
        parent = '1'
        if self._pstack:          # a connector that lies inside the open panel belongs to it and moves with it
            c = self._pstack[-1]
            if all(c.x - 1 <= a <= c.x + c.w + 1 and c.y - 1 <= b <= c.y + c.h + 1 for a, b in pts):
                parent = c.id
        self.items.append(dict(kind='e', id=self._id(), pts=pts, style=style, src=src, dst=dst, z=z, sx=sx, dx=dx, sw=sw,
                               grp=grp, head=head, parent=parent))
        return parent

    def _fstyle(self, fs, bold=False, italic=False, color=None, font=None, align='center', valign='middle'):
        return ('fontFamily=%s;fontSize=%s;fontColor=%s;fontStyle=%d;align=%s;verticalAlign=%s;'
                % (font or self.lfont, _num(fs), color or self.ink, (1 if bold else 0) + (2 if italic else 0), align, valign))

    # ------------------------------------------------------------------ text
    def t(self, s, x, y, w=None, h=None, fs=None, bold=False, italic=False, color=None, align='center', valign='middle',
          title=False, vertical=False, bg=None, long_ok=False, grp=None, z=2, rot=0):
        """Free text.  w or h left out are measured from the text.  vertical=True writes upwards in a narrow box
        (a row or axis title); rot= turns the text by degrees about its centre (a label along a slope).  Labels
        everywhere take simple HTML: <br>, <b>, <i>, <sub>, <sup>.  long_ok=True exempts a label that has to be
        long (a footnote, a table cell) from the word count."""
        fs = fs or self.fs
        font = self.tfont if title else self.lfont
        tw, th, _ = text_size(s, fs, font, bold, None if w is None else (h if vertical else w) or None)
        if w is None:
            w = (th if vertical else tw) + 8
        if h is None:
            h = (tw if vertical else th) + 4
        st = ('text;html=1;whiteSpace=wrap;spacing=0;' + self._fstyle(fs, bold, italic, color, font, align, valign)
              + ('horizontal=0;' if vertical else '') + ('fillColor=%s;' % bg if bg else '')
              + ('rotation=%s;' % _num(rot) if rot else ''))
        return self._v(s, st, x, y, w, h, role='text', fs=fs, z=z, grp=grp, font=font, bold=bold, long_ok=long_ok,
                       fc=color or self.ink)

    def _sym(self, s, x, y, w, h, fs, grp=None, color=None):
        """A drawn symbol (ellipsis, cross, tick): text that the linter does not count as a label."""
        st = 'text;html=1;spacing=0;' + self._fstyle(fs, False, False, color or self.ink)
        return self._v(s, st, x, y, w, h, role='deco', fs=None, z=2, grp=grp)

    def note(self, s, ref, where='below', gap=4, fs=None, color=None, bold=False, italic=False, w=None, long_ok=False,
             grp=None):
        """Short label placed next to a box: where = below | above | left | right."""
        fs = fs or self.fs_s
        tw, th, _ = text_size(s, fs, self.lfont, bold, w)
        tw = (w or tw) + 6
        if where == 'below':
            x, y, al = ref.cx - tw / 2, ref.b + gap, 'center'
        elif where == 'above':
            x, y, al = ref.cx - tw / 2, ref.y - gap - th, 'center'
        elif where == 'left':
            x, y, al = ref.x - gap - tw, ref.cy - th / 2, 'right'
        else:
            x, y, al = ref.r + gap, ref.cy - th / 2, 'left'
        return self.t(s, x, y, tw, th, fs=fs, color=color or self.mute, bold=bold, italic=italic, align=al,
                      long_ok=long_ok, grp=grp)

    def dim(self, s, ref, where='below', gap=3, fs=None):
        """Tensor-shape or size label in the style's accent colour, e.g. f.dim('(n×768)', cube)."""
        return self.note(s, ref, where, gap, fs or self.fs_s, self.dim_c, bold=True, italic=True)

    # ------------------------------------------------------------------ boxes
    def box(self, x, y, w, h, text='', hue=None, fill=None, stroke=None, sw=None, r=None, fs=None, bold=False, italic=False,
            fc=None, solid=False, vertical=False, dashed=False, grad=None, hatch=False, align='center', valign='middle',
            title=False, shape=None, extra='', role='node', long_ok=False, grp=None, z=0, pad=10, rot=0):
        """Labelled box.  hue = palette index (soft fill, deep border); solid=True fills with the full colour.
        w=None sizes the box to its text.  shape = a SHAPES key for a non-rectangular outline."""
        fs = fs or self.fs
        H = self.hue(hue) if hue is not None else None
        if fill is None:
            fill = (H.base if solid else H.soft) if H else '#ffffff'
        if stroke is None:
            stroke = (H.deep if H else self._c(self.S['node_stroke']))
        if fc is None:
            if fill in ('none', 'default'):
                fc = self.ink
            else:
                fc = ink_on(fill) if (solid or luminance(fill) < 0.35) else '#111111'
        if rot:
            extra += 'rotation=%s;' % _num(rot)
        if w is None:
            w = text_size(text, fs, self.lfont, bold)[0] + 2 * pad + (h * 0.3 if (r is None and self.S['r'] > 12) else 0)
        r = self.S['r'] if r is None else r
        font = self.tfont if title else self.lfont
        if shape:
            st = SHAPES[shape]
        elif r:
            st = 'rounded=1;absoluteArcSize=1;arcSize=%s;' % _num(min(2 * r, h))
        else:
            st = 'rounded=0;'
        st += ('html=1;whiteSpace=wrap;fillColor=%s;strokeColor=%s;strokeWidth=%s;spacing=2;'
               % (fill, stroke, _num(self.S.get('node_sw', 1.3) if sw is None else sw))
               + self._fstyle(fs, bold, italic, fc, font, align, valign))
        if dashed:
            st += 'dashed=1;dashPattern=5 4;'
        if grad:
            st += 'gradientColor=%s;gradientDirection=south;' % grad
        if vertical:
            st += 'horizontal=0;'
        if hatch:
            st += 'fillStyle=hatch;'
        b = self._v(text, st + extra, x, y, w, h, role=role, fs=fs if text else None, z=z, grp=grp, fill=fill, font=font,
                    bold=bold, long_ok=long_ok, fc=fc)
        b.kind = {'sum': 'ellipse', 'or': 'ellipse'}.get(shape, shape)
        return b

    def pill(self, x, y, w, h, text='', hue=None, kind='soft', **kw):
        """Rounded pill.  kind = soft | solid | grad | hatch | outline."""
        H = self.hue(hue)
        kw.setdefault('r', h / 2)
        if kind == 'solid':
            return self.box(x, y, w, h, text, hue=hue, solid=True, bold=kw.pop('bold', True), **kw)
        if kind == 'grad':
            return self.box(x, y, w, h, text, fill=H.pale, stroke=H.deep, grad=H.mid, **kw)
        if kind == 'hatch':
            g = self.group()
            self.box(x, y, w, h, '', fill=H.pale, stroke=H.deep, grp=g, r=kw['r'], role='deco')
            return self.box(x, y, w, h, text, fill=H.mid, stroke='none', hatch=True, grp=g, **kw)
        if kind == 'outline':
            return self.box(x, y, w, h, text, fill='#ffffff', stroke=H.deep, **kw)
        return self.box(x, y, w, h, text, hue=hue, **kw)

    def shape(self, kind, x, y, w, h, text='', hue=None, direction=None, **kw):
        """Any SHAPES outline: diamond, cylinder, document, cloud, hexagon, trapezoid, parallelogram, sum ...
        direction = north | south | east | west turns an outline that points one way (a triangle points east)."""
        if direction:
            kw['extra'] = kw.get('extra', '') + 'direction=%s;' % direction
        return self.box(x, y, w, h, text, hue=hue, shape=kind, **kw)

    def diamond(self, cx, cy, w, h, text='', hue=None, **kw):
        """Decision diamond centred at (cx, cy)."""
        return self.box(cx - w / 2, cy - h / 2, w, h, text, hue=hue, shape='diamond', **kw)

    def ellipse(self, cx, cy, w, h, text='', hue=None, **kw):
        """Ellipse centred at (cx, cy): a latent construct, a state, a set."""
        return self.box(cx - w / 2, cy - h / 2, w, h, text, hue=hue, shape='ellipse', **kw)

    def op(self, cx, cy, sym='+', r=None, hue=None, kind=None, fs=None):
        """Operator circle (+, ×, Σ, σ, ⊕, ·, C ...) centred at (cx, cy)."""
        r = r or self.fs * 0.78
        kind = kind or self.S['op']
        if kind == 'solid':
            H = self.hue(0 if hue is None else hue)
            fill, stroke, fc = H.base, H.deep, H.on
        else:
            fill, stroke, fc = '#ffffff', (self.hue(hue).deep if hue is not None else self.ink), self.ink
        st = ('ellipse;html=1;fillColor=%s;strokeColor=%s;strokeWidth=1.3;spacing=0;' % (fill, stroke)
              + self._fstyle(fs or self.fs * 1.05, True, False, fc))
        b = self._v(sym, st, cx - r, cy - r, 2 * r, 2 * r, role='node', z=2, fill=fill, fc=fc)
        b.kind = 'ellipse'
        return b

    def step(self, n, cx, cy, r=None, hue=None):
        """Numbered step circle (black unless a hue is given)."""
        r = r or self.fs * 0.8
        fill = self.hue(hue).base if hue is not None else '#111111'
        st = ('ellipse;html=1;fillColor=%s;strokeColor=none;spacing=0;' % fill
              + self._fstyle(self.fs * 0.95, True, False, ink_on(fill), self.lfont))
        return self._v(str(n), st, cx - r, cy - r, 2 * r, 2 * r, role='node', z=2, fill=fill, fc=ink_on(fill))

    def cube(self, x, y, w, h, hue=0, text='', depth=None, fill=None, fs=None, fc=None, flip=True, bold=True):
        """3-D feature cuboid.  The label sits on the front face."""
        H = self.hue(hue)
        fill = fill or H.base
        depth = depth or max(6, min(w, h) * 0.13)
        g = self.group()
        st = ('shape=cube;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;darkOpacity=0.08;darkOpacity2=0.2;size=%s;'
              'fillColor=%s;strokeColor=#222222;strokeWidth=1.1;%s' % (_num(depth), fill, 'flipH=1;' if flip else ''))
        b = self._v('', st, x, y, w, h, role='node', grp=g, fill=fill)
        if flip:
            self._flipped.add(b.id)
        if text:
            fx = x if flip else x + depth
            self.t(text, fx, y + depth, w - depth, h - depth, fs=fs or self.fs * 1.05, bold=bold, color=fc or ink_on(fill),
                   grp=g)
        return b

    def slabs(self, x, y, w, h, n=3, hue=0, dx=7, dy=-7, text='', fill=None, fs=None):
        """Stack of n feature maps drawn back to front; (x, y, w, h) is the front one."""
        H = self.hue(hue)
        g = self.group()
        for i in range(n - 1, -1, -1):
            f = fill or mix(H.soft, H.mid, 1 - i / max(1, n - 1))
            last = self.box(x + i * dx, y + i * dy, w, h, text if i == 0 else '', fill=f, stroke=H.deep, sw=1.1, r=0, fs=fs,
                            grp=g, role='node' if i == 0 else 'deco')
        return last

    def layers(self, x, y, labels, w=None, h=150, gap=6, hues=None, fills=None, fs=None, arrows=True, stroke='#444444'):
        """Row of narrow vertical layer bars with rotated labels.  Returns the list of bars."""
        fs = fs or self.fs_s
        w = w or fs * 1.9
        out = []
        for k, lab in enumerate(labels):
            fill = fills[k] if fills else (self.hue(hues[k]).soft if hues else '#e3e6ea')
            out.append(self.box(x + k * (w + gap), y, w, h, lab, fill=fill, stroke=stroke, sw=1.1, r=0, fs=fs, vertical=True))
            if arrows and k:
                self.arrow((out[-2].r, y + h / 2), (out[-1].x, y + h / 2), sw=1.0, size=4)
        return out

    # ------------------------------------------------------------------ panels
    def _letter_text(self, letter):
        fmt = self.S.get('letters')
        if letter is False or (letter is None and not fmt):
            return ''
        if isinstance(letter, str):
            return letter
        i = self._letter
        self._letter += 1
        fmt = fmt or 'A'
        if '\u2460' in fmt:
            return fmt.replace('\u2460', chr(0x2460 + i))
        if '1' in fmt:
            return fmt.replace('1', str(i + 1))
        return fmt.replace('a', chr(97 + i)) if 'a' in fmt else fmt.replace('A', chr(65 + i))

    def panel(self, x, y, w, h, title='', hue=0, kind=None, letter=None, fill=None, title_color=None, fs=None):
        """Container for one part of the figure, drawn in the style's own way.  Use as  `with f.panel(...) as p:`  so
        the parts drawn inside move with it in draw.io; p.inner is the area below the title."""
        kind = kind or self.S['panel']
        H = self.hue(hue)
        fs = fs or self.fs_t
        th = fs * 1.45
        L = self._letter_text(letter)
        label = ('%s %s' % (L, title)).strip() if kind not in ('titlebar', 'letter') else title
        base = 'html=1;whiteSpace=wrap;container=1;collapsible=0;recursiveResize=0;'
        tc = title_color
        inner_top = y + th + 10

        def rect(st, f, role='container'):
            return self._v('', base + st, x, y, w, h, role=role, z=-1, fill=f, title=label or title)

        if kind == 'block':
            f = fill or (H.pale if hue is not None else '#ebebeb')
            p = rect('rounded=0;fillColor=%s;strokeColor=none;' % f, f)
            self._ptitle(label, x + 8, y + 5, w - 16, th, fs, True, False, tc or (H.text if hue is not None else
                         self.hues[0].text), self.S['title_align'])
        elif kind == 'grey':
            f = fill or '#ececec'
            p = rect('rounded=1;absoluteArcSize=1;arcSize=20;fillColor=%s;strokeColor=#333333;strokeWidth=1.2;' % f, f)
            self._ptitle(label, x + 12, y + 6, w - 24, th, fs, False, False, tc or '#111111', 'left')
        elif kind == 'frame':
            p = rect('rounded=1;absoluteArcSize=1;arcSize=8;fillColor=#ffffff;strokeColor=#333333;strokeWidth=1.5;', '#ffffff')
            self._ptitle(label, x + 8, y + 5, w - 16, th * 1.1, fs * 1.12, False, False, tc or '#111111', self.S['title_align'])
            inner_top = y + th * 1.1 + 10
        elif kind == 'pastel':
            f = fill or H.soft
            p = rect('rounded=1;absoluteArcSize=1;arcSize=8;fillColor=%s;strokeColor=%s;strokeWidth=1.8;' % (f, H.base), f)
            self._ptitle(label, x + 8, y + 5, w - 16, th, fs, False, False, tc or '#111111', 'center')
        elif kind == 'titlebar':
            f = fill or tint(H.base, 0.95)
            bar = fs * 1.9
            p = rect('rounded=1;absoluteArcSize=1;arcSize=10;fillColor=%s;strokeColor=%s;strokeWidth=2;' % (f, H.base), f)
            with p:
                self._v('', 'rounded=1;absoluteArcSize=1;arcSize=10;html=1;fillColor=%s;strokeColor=%s;strokeWidth=2;'
                        % (H.base, H.base), x, y, w, bar, role='deco', fill=H.base)
                tx = x + 12
                if L:
                    d = bar * 0.7
                    self._v(L, 'ellipse;html=1;fillColor=#ffffff;strokeColor=none;spacing=0;'
                            + self._fstyle(fs * 0.92, True, False, H.text, self.tfont), x + 10, y + (bar - d) / 2, d, d,
                            role='deco', fill='#ffffff')
                    tx = x + 18 + d
                self.t(title, tx, y, w - (tx - x) - 8, bar, fs=fs, bold=True, color=H.on, align='left', title=True)
            inner_top = y + bar + 10
        elif kind == 'dashed':
            f = fill or tint(H.base, 0.94)
            p = rect('rounded=1;absoluteArcSize=1;arcSize=18;fillColor=%s;strokeColor=%s;strokeWidth=1.5;dashed=1;'
                     'dashPattern=5 4;' % (f, H.deep), f)
            self._ptitle(label, x + 14, y + 7, w - 28, th, fs * 1.05, True, True, tc or H.text, 'left')
        elif kind == 'card':
            f = fill or tint(H.base, 0.93)
            p = rect('rounded=1;absoluteArcSize=1;arcSize=26;fillColor=%s;strokeColor=%s;strokeWidth=2.6;' % (f, H.base), f)
            self._ptitle(label, x + 14, y + 8, w - 28, th, fs, True, False, tc or H.text, 'left')
        elif kind == 'band':
            f = fill or H.soft
            p = rect('rounded=1;absoluteArcSize=1;arcSize=14;fillColor=%s;gradientColor=%s;gradientDirection=south;'
                     'strokeColor=%s;strokeWidth=1.4;' % (H.pale, f, H.base), f)
            self._ptitle(label, x + 12, y + 6, w - 24, th, fs, True, False, tc or '#111111', 'left')
        elif kind == 'zoom':
            p = rect('rounded=0;fillColor=%s;strokeColor=%s;strokeWidth=2.2;dashed=1;dashPattern=8 5;'
                     % (fill or '#ffffff', H.base), fill or '#ffffff')
            self._ptitle(label, x + 8, y + 5, w - 16, th, fs, True, False, tc or H.text,
                         self.S['title_align'] if 'title_align' in self._given else 'center')
        elif kind in ('tab', 'ribbon'):
            f = fill or (tint(H.base, 0.95) if kind == 'tab' else '#ffffff')
            p = rect('rounded=1;absoluteArcSize=1;arcSize=12;fillColor=%s;strokeColor=%s;strokeWidth=1.8;' % (f, H.base), f)
            tw = min(w - 24, text_size(label, fs, self.tfont, True)[0] + 36)
            th = fs * 1.6
            tx = x + 16 if kind == 'tab' else x + (w - tw) / 2
            if label:
                solid = kind == 'tab'
                self.box(tx, y - th * 0.5, tw, th, label, fill=H.base if solid else '#ffffff', stroke=H.base, sw=1.8,
                         r=5 if solid else th / 2, fs=fs, bold=True, fc=H.on if solid else H.text, title=True, role='deco',
                         long_ok=True)
            inner_top = y + th * 0.5 + 10
        elif kind == 'side':
            f = fill or tint(H.base, 0.94)
            strip = fs * 1.9
            p = rect('rounded=0;fillColor=%s;strokeColor=%s;strokeWidth=1.5;' % (f, H.base), f)
            with p:
                self._v('', 'rounded=0;html=1;fillColor=%s;strokeColor=%s;strokeWidth=1.5;' % (H.base, H.base), x, y, strip, h,
                        role='deco', fill=H.base)
                if label:
                    self.t(label, x, y, strip, h, fs=fs, bold=True, color=H.on, vertical=True, title=True, long_ok=True)
            p.inner = Box(self, x + strip + 10, y + 10, w - strip - 20, h - 20)
            return p
        elif kind == 'underline':
            p = rect('fillColor=none;strokeColor=none;', None)
            self._ptitle(label, x, y, w, th, fs, True, False, tc or H.text, 'left')
            self.line((x, y + th + 3), (x + w, y + th + 3), color='#b8bec7', sw=1.0, z=0)
            self.line((x, y + th + 3), (x + min(w, 70), y + th + 3), color=H.base, sw=3.2, z=0)
            inner_top = y + th + 14
        elif kind == 'shadow':
            p = rect('rounded=1;absoluteArcSize=1;arcSize=12;fillColor=#ffffff;strokeColor=#cfd4da;strokeWidth=1.2;shadow=1;',
                     '#ffffff')
            if label:
                self._v('', 'rounded=0;html=1;fillColor=%s;strokeColor=none;' % H.base, x + 14, y + 10 + th * 0.2, th * 0.3,
                        th * 0.6, role='deco', fill=H.base)
                self._ptitle(label, x + 20 + th * 0.3, y + 8, w - 34 - th * 0.3, th, fs, True, False, tc or '#111111', 'left')
        elif kind == 'corner':
            p = rect('fillColor=none;strokeColor=none;', None)
            c = min(w, h) * 0.07 + 8
            for (px, py, sx, sy) in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
                self.line((px + sx * c, py), (px, py), (px, py + sy * c), color=H.base, sw=2.6, z=0)
            self._ptitle(label, x + 8, y + 5, w - 16, th, fs, True, False, tc or H.text, 'center')
        elif kind == 'bracket':
            p = rect('fillColor=none;strokeColor=none;', None)
            self.bracket(x, x + w, y + th + 2, label, fs=fs)
            inner_top = y + th + 22
        elif kind == 'letter':
            p = rect('fillColor=none;strokeColor=none;', None)
            lw = 0
            if L:
                lw = fs * 1.2
                self.t(L, x, y, lw, th, fs=fs * 1.15, bold=True, align='left', title=True)
            if title:
                self.t(title, x + lw, y, w - lw, th, fs=fs, align='left', title=True, long_ok=True)
        else:
            p = rect('fillColor=none;strokeColor=none;', None)
            inner_top = y
        p.inner = Box(self, x + 12, inner_top, w - 24, y + h - inner_top - 12)
        return p

    def _ptitle(self, s, x, y, w, h, fs, bold, italic, color, align):
        if s:
            self.t(s, x, y, w, h, fs=fs, bold=bold, italic=italic, color=color, align=align, title=True, long_ok=True)

    def tile(self, x, y, w, h, hue=0, label=None, sw=2.4, r=5, fill='#ffffff', fs=None):
        """White tile with a thick coloured border for a picture or a data mark; the label goes below it."""
        H = self.hue(hue)
        b = self.box(x, y, w, h, '', fill=fill, stroke=H.base, sw=sw, r=r)
        if label:
            self.note(label, b, 'below', 4, fs or self.fs_s, color=self.ink, long_ok=True)
        return b

    def barbox(self, x, y, w, h, text='', hue=0, bar=5, fs=None, bold=False):
        """White node with a thin coloured bar along its top edge."""
        H = self.hue(hue)
        g = self.group()
        b = self.box(x, y, w, h, text, fill='#ffffff', stroke='#b8bec7', sw=1.1, r=0, fs=fs, bold=bold, grp=g)
        self._v('', 'rounded=0;html=1;fillColor=%s;strokeColor=none;' % H.base, x, y, w, bar, role='deco', grp=g, fill=H.base)
        return b

    def zoom(self, x, y, w, h, title='', hue=0, **kw):
        """Dashed detail panel for the novel block."""
        return self.panel(x, y, w, h, title, hue=hue, kind='zoom', letter=False, **kw)

    def frame(self, x, y, w, h, title='', **kw):
        """Thin outer phase frame (white, dark border, centred title)."""
        return self.panel(x, y, w, h, title, kind='frame', letter=False, **kw)

    def bracket(self, x1, x2, y, title='', side='top', depth=10, color=None, fs=None, sw=1.5, bold=True):
        """Square bracket that marks a lane, with its title outside the bracket.  side = top | bottom."""
        c = color or self.ink
        d = depth if side == 'top' else -depth
        self.arrow((x1, y + d), (x1, y), (x2, y), (x2, y + d), color=c, sw=sw, end='none')
        if title:
            fs = fs or self.fs_t
            th = fs * 1.35
            self.t(title, x1, y - th - 3 if side == 'top' else y + 3, x2 - x1, th, fs=fs, bold=bold, color=c, title=True,
                   long_ok=True)

    def vbracket(self, y1, y2, x, title='', side='left', depth=10, color=None, fs=None, sw=1.5):
        """Vertical bracket beside a group of rows, with its title (written upwards) outside the bracket.
        side = left | right."""
        c = color or self.ink
        d = depth if side == 'left' else -depth
        self.arrow((x + d, y1), (x, y1), (x, y2), (x + d, y2), color=c, sw=sw, end='none')
        if title:
            fs = fs or self.fs_t
            tw = fs * 1.35
            self.t(title, x - tw - 3 if side == 'left' else x + 3, y1, tw, y2 - y1, fs=fs, bold=True, color=c, vertical=True,
                   title=True, long_ok=True)

    # ------------------------------------------------------------------ connectors
    def _estyle(self, color, sw, end, start, dashed, curved, rounded, size, jump):
        s = ('html=1;edgeStyle=none;rounded=%d;strokeColor=%s;strokeWidth=%s;endArrow=%s;startArrow=%s;endFill=1;startFill=1;'
             'endSize=%s;startSize=%s;' % (1 if rounded else 0, color, _num(sw), end, start, _num(size), _num(size)))
        if dashed:
            s += 'dashed=1;dashPattern=6 4;'
        if curved:
            s += 'curved=1;'
        if jump:
            s += 'jumpStyle=arc;jumpSize=8;'
        return s

    def arrow(self, *pts, color=None, sw=None, dashed=False, end=None, start='none', label=None, lfs=None, lcolor=None,
              lpos=0.5, loff=(0, -11), litalic=True, lbg=None, lbold=False, curved=False, rounded=False, size=None, jump=False, z=1, _src=None,
              _dst=None, _sx=None, _dx=None):
        """Arrow through the given points: f.arrow((x1, y1), (x2, y2), ...).  end/start = block | open | classic | oval |
        diamond | none.  label is placed beside the path at lpos (0..1 along its length) shifted by loff."""
        if len(pts) == 1:
            pts = pts[0]
        pts = [_pt(p) for p in pts]
        sw = self.arrow_w if sw is None else sw
        end = end or self.S.get('end', 'block')
        color = color or self.arrow_c
        size = size or (5.5 if sw < 2 else 7)
        g = self.group() if label else None
        ep = self._e(pts, self._estyle(color, sw, end, start, dashed, curved, rounded, size, jump), _src, _dst, z, _sx, _dx,
                     sw, grp=g, head=(end != 'none' or start != 'none'))
        if label:
            lx, ly = _along(pts, lpos)
            fs = lfs or self.fs_s
            tw, th, _ = text_size(label, fs, self.lfont)
            self.t(label, lx + loff[0] - tw / 2 - 3, ly + loff[1] - th / 2, tw + 6, th, fs=fs, italic=litalic, bold=lbold,
                   color=lcolor or self.ink, bg=lbg, grp=g)
            self.items[-1]['parent'] = ep          # same parent as its line, so the label is painted over the line
        return pts

    def line(self, *pts, **kw):
        """Plain line through the points (no arrowhead): a rule, an axis, a guide."""
        kw.setdefault('end', 'none')
        return self.arrow(*pts, **kw)

    def link(self, a, b, route='auto', src=None, dst=None, mid=None, gap=0, **kw):
        """Arrow from box a to box b that stays attached to both in draw.io.
        route = auto | straight | hv | vh | hvh | vhv;  src/dst = left | right | top | bottom or an (fx, fy) fraction;
        mid = the x (hvh) or y (vhv) of the middle segment."""
        A, B = isinstance(a, Box), isinstance(b, Box)
        if A and B and (src is None or dst is None):
            hs, hd = ('right', 'left') if b.cx >= a.cx else ('left', 'right')
            vs, vd = ('bottom', 'top') if b.cy >= a.cy else ('top', 'bottom')
            side_by_side = b.x >= a.r - 1 or b.r <= a.x + 1
            pick = {'hvh': (hs, hd), 'vhv': (vs, vd), 'hv': (hs, vd), 'vh': (vs, hd)}.get(
                route, (hs, hd) if side_by_side else (vs, vd))
            src, dst = src or pick[0], dst or pick[1]
        src, dst = src or 'right', dst or 'left'
        p1 = _pt(a, _anchor(src)) if A else _pt(a)
        p2 = _pt(b, _anchor(dst)) if B else _pt(b)
        horiz = (src in ('left', 'right')) if isinstance(src, str) else abs(p2[0] - p1[0]) >= abs(p2[1] - p1[1])
        if route == 'auto':
            if abs(p1[1] - p2[1]) < 1.5 or abs(p1[0] - p2[0]) < 1.5:
                route = 'straight'
            elif horiz and isinstance(dst, str) and dst in ('top', 'bottom'):
                route = 'hv'
            elif (not horiz) and isinstance(dst, str) and dst in ('left', 'right'):
                route = 'vh'
            else:
                route = 'hvh' if horiz else 'vhv'
        if route == 'hv':
            pts = [p1, (p2[0], p1[1]), p2]
        elif route == 'vh':
            pts = [p1, (p1[0], p2[1]), p2]
        elif route == 'hvh':
            mx = (p1[0] + p2[0]) / 2 if mid is None else mid
            pts = [p1, (mx, p1[1]), (mx, p2[1]), p2]
        elif route == 'vhv':
            my = (p1[1] + p2[1]) / 2 if mid is None else mid
            pts = [p1, (p1[0], my), (p2[0], my), p2]
        else:
            pts = [p1, p2]
        if gap:
            pts[0] = _toward(pts[0], pts[1], gap)
            pts[-1] = _toward(pts[-1], pts[-2], gap)
        fr = lambda bx, p: ((p[0] - bx.x) / bx.w if bx.w else 0.5, (p[1] - bx.y) / bx.h if bx.h else 0.5)
        return self.arrow(*pts, _src=a.id if A and not gap else None, _dst=b.id if B and not gap else None,
                          _sx=fr(a, p1) if A else None, _dx=fr(b, p2) if B else None, **kw)

    def join(self, a, b, gap=0, **kw):
        """Straight arrow between the outlines of two shapes along the line of their centres (ellipses and diamonds
        included): the connector of path models, hubs and graphs.  It stays attached in draw.io."""
        p, q = _outline_pt(a, b.c), _outline_pt(b, a.c)
        if gap:
            p, q = _toward(p, q, gap), _toward(q, p, gap)
        fr = lambda bx, pt: ((pt[0] - bx.x) / bx.w, (pt[1] - bx.y) / bx.h)
        return self.arrow(p, q, _src=None if gap else a.id, _dst=None if gap else b.id, _sx=fr(a, p), _dx=fr(b, q), **kw)

    def dot(self, x, y, r=4, color=None):
        """Junction dot where a line branches."""
        return self._v('', 'ellipse;html=1;fillColor=%s;strokeColor=none;' % (color or self.arrow_c), x - r, y - r, 2 * r,
                       2 * r, role='deco', z=2)

    def chain(self, boxes, **kw):
        """Link consecutive boxes."""
        for a, b in zip(boxes, boxes[1:]):
            self.link(a, b, **kw)

    def flow(self, cx, cy, direction='east', color='#8a929c', w=26, h=36):
        """Fat block arrow between panels, centred at (cx, cy).  direction = east | west | south | north."""
        st = ('shape=singleArrow;html=1;arrowWidth=0.46;arrowSize=0.55;fillColor=%s;strokeColor=none;direction=%s;'
              % (color, direction))
        if direction in ('north', 'south'):
            w, h = h, w
        return self._v('', st, cx - w / 2, cy - h / 2, w, h, role='node', z=1, fill=color)

    def between(self, a, b, **kw):
        """Fat block arrow centred in the gap between two panels."""
        if b.x >= a.r:
            return self.flow((a.r + b.x) / 2, (max(a.y, b.y) + min(a.b, b.b)) / 2, 'east', **kw)
        if b.r <= a.x:
            return self.flow((b.r + a.x) / 2, (max(a.y, b.y) + min(a.b, b.b)) / 2, 'west', **kw)
        if b.y >= a.b:
            return self.flow((max(a.x, b.x) + min(a.r, b.r)) / 2, (a.b + b.y) / 2, 'south', **kw)
        return self.flow((max(a.x, b.x) + min(a.r, b.r)) / 2, (b.b + a.y) / 2, 'north', **kw)

    def zoom_link(self, small, big, color=None, sw=1.2):
        """Two dashed guide lines from a small block to its detail panel."""
        c = color or self.mute
        if big.y >= small.b:
            pairs = [(small.bl, big.tl), (small.br, big.tr)]
        elif big.b <= small.y:
            pairs = [(small.tl, big.bl), (small.tr, big.br)]
        elif big.x >= small.r:
            pairs = [(small.tr, big.tl), (small.br, big.bl)]
        else:
            pairs = [(small.tl, big.tr), (small.bl, big.br)]
        for p, q in pairs:
            self.arrow(p, q, color=c, sw=sw, dashed=True, end='none', z=0)

    # ------------------------------------------------------------------ data marks
    def matrix(self, x, y, rows, cols, cell=None, values=None, cmap_='blues', stack=1, sdx=6, sdy=-6, stroke='#333333',
               sw=0.8, seed=0, text=False, fmt='%.2f', fs=None, vmin=None, vmax=None, gap=None, mark=None,
               mark_color='#c2185b'):
        """Tensor drawn as a grid of coloured cells.  rows/cols may be (n, m): n cells, an ellipsis gap, then m cells.
        values = 2-D list (real numbers from the paper where you have them); None draws a neutral seeded pattern.
        stack > 1 draws copies behind (channels, heads).  mark = (r0, c0, r1, c1) outlines a block of cells."""
        cell = cell or self.fs * 1.05
        gap = cell * 0.75 if gap is None else gap
        r1, r2 = rows if isinstance(rows, (tuple, list)) else (rows, 0)
        c1, c2 = cols if isinstance(cols, (tuple, list)) else (cols, 0)
        R, C = r1 + r2, c1 + c2
        if values is None:
            st = (seed * 7919 + R * 131 + C * 17 + 1) & 0x7fffffff
            values = []
            for _ in range(R):
                row = []
                for _ in range(C):
                    st = (1103515245 * st + 12345) & 0x7fffffff
                    row.append(0.12 + 0.76 * (st / 0x7fffffff))
                values.append(row)
            lo, hi = 0.0, 1.0
        else:
            flat = [v for row in values for v in row]
            lo = min(flat) if vmin is None else vmin
            hi = max(flat) if vmax is None else vmax
        span = (hi - lo) or 1.0
        xs = [x + j * cell + (gap if j >= c1 and c2 else 0) for j in range(C)]
        ys = [y + i * cell + (gap if i >= r1 and r2 else 0) for i in range(R)]
        W_, H_ = xs[-1] + cell - x, ys[-1] + cell - y
        g = self.group()
        base = 'rounded=0;html=1;strokeColor=%s;strokeWidth=%s;' % (stroke, _num(sw))
        for s in range(stack - 1, 0, -1):
            f = cmap(cmap_, 0.35 + 0.1 * (s % 3))
            for i in range(R):
                for j in range(C):
                    self._v('', base + 'fillColor=%s;' % f, xs[j] + s * sdx, ys[i] + s * sdy, cell, cell, role='deco', grp=g)
        fs = fs or cell * 0.42
        for i in range(R):
            for j in range(C):
                v = (values[i][j] - lo) / span
                f = cmap(cmap_, v)
                val = (fmt % values[i][j]) if text else ''
                self._v(val, base + 'fillColor=%s;' % f + (self._fstyle(fs, False, False, ink_on(f)) if text else ''),
                        xs[j], ys[i], cell, cell, role='deco', grp=g, fill=f)
        if c2:
            for i in range(R):
                self._sym('…', x + c1 * cell, ys[i], gap, cell, cell * 0.6, g)
        if r2:
            for j in range(C):
                self._sym('⋮', xs[j], y + r1 * cell, cell, gap, cell * 0.6, g)
        if mark:
            a, b_, c, d = mark
            self._v('', 'rounded=0;html=1;fillColor=none;strokeColor=%s;strokeWidth=2.4;' % mark_color, xs[b_], ys[a],
                    xs[d] + cell - xs[b_], ys[c] + cell - ys[a], role='deco', grp=g, z=1)
        out = self._v('', 'rounded=0;html=1;fillColor=none;strokeColor=none;', x, y, W_, H_, role='node', grp=g)
        out.outer = Box(self, x, y + min(0, (stack - 1) * sdy), W_ + (stack - 1) * abs(sdx), H_ + (stack - 1) * abs(sdy))
        return out

    def vector(self, x, y, n, cell=None, values=None, cmap_='blues', vertical=False, **kw):
        """One row (or column) of cells."""
        vals = None if values is None else ([[v] for v in values] if vertical else [list(values)])
        return self.matrix(x, y, n if vertical else 1, 1 if vertical else n, cell, vals, cmap_, **kw)

    def heat(self, x, y, w, h, data, cmap_='viridis', border='#333333', vmin=None, vmax=None, px=6):
        """Heat-map of a 2-D array as an embedded picture (use matrix() for small tensors that should stay editable)."""
        flat = [v for row in data for v in row]
        lo = min(flat) if vmin is None else vmin
        hi = max(flat) if vmax is None else vmax
        span = (hi - lo) or 1.0
        if Image is None:
            raise RuntimeError('heat() needs Pillow; use matrix() or install Pillow')
        R, C = len(data), len(data[0])
        im = Image.new('RGB', (C, R))
        im.putdata([_rgb(cmap(cmap_, (v - lo) / span)) for row in data for v in row])
        im = im.resize((C * px, R * px), Image.NEAREST)
        return self.img(im, x, y, w, h, border=border, crop=False, px=max(C, R) * px)

    def img(self, src, x, y, w=None, h=None, border=None, px=700, jpeg=False, crop=True):
        """Embed a picture (path or PIL image).  Give w or h; the other follows the aspect ratio."""
        if Image is None:
            if w is None or h is None:
                raise RuntimeError('without Pillow give both w and h')
            raw = open(src, 'rb').read()
            mime = 'jpeg' if str(src).lower().endswith(('jpg', 'jpeg')) else ('svg+xml' if str(src).lower().endswith('svg') else 'png')
        else:
            if isinstance(src, str) and src.lower().endswith('.svg'):
                if w is None or h is None:
                    raise RuntimeError('give both w and h for an SVG picture')
                raw, mime = open(src, 'rb').read(), 'svg+xml'
            else:
                im = Image.open(src) if isinstance(src, str) else src
                im = im.convert('RGB' if jpeg else 'RGBA')
                if crop and not jpeg:
                    bb = im.getbbox()
                    if bb:
                        im = im.crop(bb)
                a = im.size[0] / im.size[1]
                if w is None and h is None:
                    w = im.size[0]
                if w is None:
                    w = h * a
                if h is None:
                    h = w / a
                if max(im.size) > px:
                    im.thumbnail((px, px), Image.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, 'JPEG', quality=90) if jpeg else im.save(buf, 'PNG', optimize=True)
                raw, mime = buf.getvalue(), ('jpeg' if jpeg else 'png')
        st = 'shape=image;html=1;imageAspect=0;image=data:image/%s,%s;' % (mime, base64.b64encode(raw).decode())
        if border:
            st += 'imageBorder=%s;strokeWidth=1;' % border
        return self._v('', st, x, y, w, h, role='image')

    def polygon(self, pts, fill='#cccccc', stroke='none', sw=1.0, opacity=None, role='deco', grp=None, z=0):
        """Filled polygon through absolute points (funnels, area under a curve, custom outlines)."""
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0, w, h = min(xs), min(ys), (max(xs) - min(xs)) or 1.0, (max(ys) - min(ys)) or 1.0
        coords = ','.join('[%.4f,%.4f]' % ((px - x0) / w, (py - y0) / h) for px, py in pts)
        st = ('shape=mxgraph.basic.polygon;polyCoords=[%s];polyline=0;html=1;fillColor=%s;strokeColor=%s;strokeWidth=%s;'
              % (coords, fill, stroke, _num(sw)))
        if opacity is not None:
            st += 'opacity=%d;' % opacity
        return self._v('', st, x0, y0, w, h, role=role, grp=grp, z=z, fill=fill)

    def band(self, x1, a1, b1, x2, a2, b2, fill='#999999', opacity=55, n=20, stroke='none', grp=None):
        """Flow band from the vertical span (x1, a1..b1) to the span (x2, a2..b2) with an eased S-shape: one ribbon of
        a Sankey or alluvial diagram.  Make its thickness proportional to the quantity that it carries."""
        def ease(t):
            return t * t * (3 - 2 * t)
        top = [(x1 + (x2 - x1) * i / float(n), a1 + (a2 - a1) * ease(i / float(n))) for i in range(n + 1)]
        bot = [(x1 + (x2 - x1) * i / float(n), b1 + (b2 - b1) * ease(i / float(n))) for i in range(n, -1, -1)]
        return self.polygon(top + bot, fill=fill, stroke=stroke, opacity=opacity, grp=grp, z=-1)

    def measure(self, p1, p2, text='', color=None, fs=None, tick=6, sw=1.0, gap=3):
        """Dimension line of an engineering drawing between two points on one horizontal or one vertical line: thin
        line, arrowheads at both ends, end ticks, and the size written above (or to the left of) its middle."""
        (x1, y1), (x2, y2) = _pt(p1), _pt(p2)
        c = color or self.ink
        fs = fs or self.fs_s
        self.arrow((x1, y1), (x2, y2), color=c, sw=sw, start='classic', end='classic', size=4.5)
        tw, th, _ = text_size(text, fs, self.lfont)
        if abs(y2 - y1) < abs(x2 - x1):
            for x in (x1, x2):
                self.line((x, y1 - tick), (x, y1 + tick), color=c, sw=sw)
            return self.t(text, (x1 + x2) / 2 - tw / 2 - 3, y1 - th - gap, tw + 6, th, fs=fs, color=c) if text else None
        for y in (y1, y2):
            self.line((x1 - tick, y), (x1 + tick, y), color=c, sw=sw)
        return self.t(text, x1 - th - gap, (y1 + y2) / 2 - tw / 2 - 3, th, tw + 6, fs=fs, color=c, vertical=True) if text else None

    def leader(self, text, to, at, color=None, fs=None, sw=1.0, dot=2.6, bold=False, italic=False):
        """Call-out of a technical drawing: `text` written at the point `at`, joined by a thin line to a dot on the
        part at `to`.  Use it where a part is too small or too crowded to carry its own label."""
        (tx, ty), (ax, ay) = _pt(to), _pt(at)
        c = color or self.ink
        fs = fs or self.fs_s
        tw, th, _ = text_size(text, fs, self.lfont, bold)
        left = ax >= tx
        self.line((tx, ty), (ax, ay), color=c, sw=sw)
        self.dot(tx, ty, r=dot, color=c)
        return self.t(text, ax + 4 if left else ax - tw - 10, ay - th / 2, tw + 6, th, fs=fs, color=c, bold=bold,
                      italic=italic, align='left' if left else 'right')

    def curve(self, x, y, w, h, ys, xs=None, color=None, sw=1.8, ymin=None, ymax=None, fill=None, dashed=False, grp=None,
              fill_to=None):
        """Line plot of real values inside the rectangle (loss curve, ROC, signal trace).  fill = colour between the
        curve and the value fill_to (the bottom of the rectangle unless given)."""
        n = len(ys)
        xs = list(range(n)) if xs is None else list(xs)
        lo = min(ys) if ymin is None else ymin
        hi = max(ys) if ymax is None else ymax
        xl, xh = min(xs), max(xs)
        sx, sy = (xh - xl) or 1.0, (hi - lo) or 1.0
        pts = [(x + (a - xl) / sx * w, y + h - (b - lo) / sy * h) for a, b in zip(xs, ys)]
        c = color or self.hues[0].base
        if fill:
            yb = y + h if fill_to is None else y + h - (fill_to - lo) / sy * h
            self.polygon(pts + [(pts[-1][0], yb), (pts[0][0], yb)], fill=fill, grp=grp)
        self.arrow(*pts, color=c, sw=sw, end='none', dashed=dashed, rounded=True, z=1)
        return Box(self, x, y, w, h)

    def axes(self, x, y, w, h, xlabel='', ylabel='', color='#333333', sw=1.1, frame=False, fs=None, fill=None, grp=None):
        """Plot frame: an L-shaped pair of axes, or a full box when frame=True.  Draw it before the curves."""
        fs = fs or self.fs_s
        st = 'rounded=0;html=1;fillColor=%s;strokeColor=%s;strokeWidth=%s;' % (fill or 'none', color if frame else 'none',
                                                                             _num(sw))
        self._v('', st, x, y, w, h, role='area', fill=fill)
        if not frame:
            self.arrow((x, y), (x, y + h), (x + w, y + h), color=color, sw=sw, end='none', z=0)
        b = Box(self, x, y, w, h)
        if xlabel:
            self.note(xlabel, b, 'below', 3, fs, color=self.ink, italic=True)
        if ylabel:
            th = fs * 1.3
            self.t(ylabel, x - th - 3, y, th, h, fs=fs, italic=True, vertical=True)
        return b

    def bars(self, x, y, w, h, values, hues=None, colors=None, vmax=None, gap=0.28, horizontal=False, labels=None, fmt=None,
             fs=None, stroke='none', track=None):
        """Bar chart of real values inside the rectangle.  Returns the bars.  horizontal=True with labels= and fmt= gives
        a labelled ranking; track = colour of the empty remainder of each bar."""
        n = len(values)
        vmax = vmax or max(values) or 1.0
        fs = fs or self.fs_s
        g = self.group()
        out = []
        step = (h if horizontal else w) / n
        thick = step * (1 - gap)
        for i, v in enumerate(values):
            c = colors[i % len(colors)] if colors else self.hue(hues[i % len(hues)] if hues else i).base
            if horizontal:
                by = y + i * step + (step - thick) / 2
                if track:
                    self._v('', 'rounded=0;html=1;fillColor=%s;strokeColor=none;' % track, x, by, w, thick, role='deco', grp=g)
                bx = self._v('', 'rounded=0;html=1;fillColor=%s;strokeColor=%s;' % (c, stroke), x, by, max(1, w * v / vmax),
                             thick, role='deco', grp=g, fill=c)
                if labels:
                    self.note(labels[i], Box(self, x, by, w, thick), 'left', 6, fs, color=self.ink)
                if fmt:
                    self.note(fmt % v, Box(self, x, by, w, thick), 'right', 5, fs, color=self.ink)
            else:
                bh = max(1, h * v / vmax)
                bxp = x + i * step + (step - thick) / 2
                bx = self._v('', 'rounded=0;html=1;fillColor=%s;strokeColor=%s;' % (c, stroke), bxp, y + h - bh, thick, bh,
                             role='deco', grp=g, fill=c)
                if labels:
                    self.note(labels[i], Box(self, bxp, y, thick, h), 'below', 3, fs, color=self.ink)
                if fmt:
                    self.note(fmt % v, bx, 'above', 2, fs, color=self.ink)
            out.append(bx)
        self._v('', 'rounded=0;html=1;fillColor=none;strokeColor=none;', x, y, w, h, role='area')
        return out

    def hist(self, x, y, w, h, counts, color=None, **kw):
        """Histogram: bars() without gaps."""
        return self.bars(x, y, w, h, counts, colors=[color or self.hues[0].base], gap=0.06, **kw)

    def gradbar(self, x, y, w, h, c1, c2, marker=None, mlabel=None, lo=None, hi=None, r=None):
        """Colour scale bar with an optional marker at marker in [0, 1]."""
        b = self.box(x, y, w, h, '', fill=c1, grad=c2, stroke='#333333', sw=0.9, r=h / 2 if r is None else r,
                     extra='gradientDirection=east;')
        if marker is not None:
            mx = x + w * marker
            self.polygon([(mx - 6, y - 10), (mx + 6, y - 10), (mx, y - 1)], fill=self.ink)
            if mlabel:
                self.t(mlabel, mx + 8, y - 20, None, None, fs=self.fs_s, bold=True, align='left')
        if lo:
            self.note(lo, b, 'left', 6, color=self.ink)
        if hi:
            self.note(hi, b, 'right', 6, color=self.ink)
        return b

    def tokens(self, x, y, labels, h=None, gap=4, w=None, hue=None, fills=None, mark=(), mark_hue=4, fs=None, r=4,
               stroke=None, pad=7):
        """Row of token boxes sized to their text.  mark = indices drawn in the accent colour."""
        fs = fs or self.fs_s
        h = h or fs * 1.75
        out, cx = [], x
        H, M = self.hue(hue), self.hue(mark_hue)
        for i, lab in enumerate(labels):
            ww = w or (text_size(lab, fs, self.lfont)[0] + 2 * pad)
            if fills:
                f, s = fills[i], stroke or shade(fills[i], 0.35)
            elif i in mark:
                f, s = M.mid, M.deep
            else:
                f, s = (H.soft, H.deep) if hue is not None else ('#ffffff', stroke or '#666666')
            out.append(self.box(cx, y, ww, h, lab, fill=f, stroke=s, sw=1.0, r=r, fs=fs, bold=i in mark))
            cx += ww + gap
        return out

    def doc(self, x, y, w, h, lines, fs=None, mono=False, mark=None, fill='#fffdf0', stroke='#b59b00', pad=8, mark_fill=None,
            align='left'):
        """Thumbnail of a text document, log or code listing: real lines, with marked lines shaded.
        A line may be a (term, text) pair; mark = set of line indices, or {index: colour}."""
        fs = fs or self.fs_s
        g = self.group()
        b = self.box(x, y, w, h, '', fill=fill, stroke=stroke, sw=1.2, r=0, grp=g)
        lh = (h - 2 * pad) / max(1, len(lines))
        mark = mark or {}
        for i, ln in enumerate(lines):
            if i in mark:
                c = mark[i] if isinstance(mark, dict) else (mark_fill or tint(self.hue(4).base, 0.72))
                self._v('', 'rounded=0;html=1;fillColor=%s;strokeColor=none;' % c, x + 2, y + pad + i * lh, w - 4, lh,
                        role='deco', grp=g)
            st = ('text;html=1;whiteSpace=nowrap;overflow=hidden;spacing=0;'
                  + self._fstyle(fs, False, False, self.ink, 'Courier New' if mono else self.lfont, align))
            if isinstance(ln, (tuple, list)):
                ln = '<b>%s</b>&nbsp;&nbsp;&nbsp;%s' % (_html.escape(ln[0]), _html.escape(ln[1]))
            elif '<' not in ln:
                ln = _html.escape(ln).replace('  ', '&nbsp;&nbsp;')
            self._v(ln, st, x + pad, y + pad + i * lh, w - 2 * pad, lh, role='deco', grp=g, fs=fs, long_ok=True)
        return b

    def table(self, x, y, col_w, row_h, rows, header=True, hue=0, fs=None, fills=None, bold=(), stroke='#333333',
              align='center'):
        """Small table of real values.  fills = {(row, col): colour}, which also overrides the header tint;
        bold = set of (row, col); row_h is one height for all rows.  Returns a Box around the whole table."""
        fs = fs or self.fs_s
        ncol = max(len(r) for r in rows)
        cw = col_w if isinstance(col_w, (list, tuple)) else [col_w] * ncol
        H = self.hue(hue)
        g = self.group()
        for i, row in enumerate(rows):
            cx = x
            for j, val in enumerate(row):
                head = header and i == 0
                f = (fills or {}).get((i, j), H.soft if head else '#ffffff')
                self.box(cx, y + i * row_h, cw[j], row_h, str(val), fill=f, stroke=stroke, sw=0.9, r=0, fs=fs,
                         bold=head or (i, j) in bold, grp=g, role='deco', align=align, long_ok=True)
                cx += cw[j]
        return self._v('', 'rounded=0;html=1;fillColor=none;strokeColor=none;', x, y, sum(cw), row_h * len(rows), role='node',
                       grp=g)

    def mlp(self, x, y, w, h, layers=(4, 6, 6, 3), r=None, hues=None, edge='#9aa3ad', sw=0.6):
        """Fully connected network sketch."""
        g = self.group()
        r = r or min(w / (len(layers) * 5.0), h / (max(layers) * 2.6))
        cols = []
        for i, n in enumerate(layers):
            cx = x + r + i * (w - 2 * r) / max(1, len(layers) - 1)
            cols.append([(cx, y + h / 2 + (j - (n - 1) / 2) * (h - 2 * r) / max(1, max(layers) - 1)) for j in range(n)])
        for a, b in zip(cols, cols[1:]):
            for p in a:
                for q in b:
                    self.arrow(p, q, color=edge, sw=sw, end='none', z=0)
        for i, col in enumerate(cols):
            H = self.hue(hues[i] if hues else i)
            for (cx, cy) in col:
                self._v('', 'ellipse;html=1;fillColor=%s;strokeColor=%s;strokeWidth=1;' % (H.mid, H.deep), cx - r, cy - r,
                        2 * r, 2 * r, role='deco', grp=g, z=2)
        return self._v('', 'rounded=0;html=1;fillColor=none;strokeColor=none;', x, y, w, h, role='node', grp=g)

    def graph(self, pts, edges, r=8, hues=None, hue=0, labels=None, edge='#777777', sw=1.2, mark=(), mark_hue=4, fs=None):
        """Node-link graph at explicit points.  hues = per-node palette indices; mark = edges drawn bold."""
        g = self.group()
        for (i, j) in edges:
            hot = (i, j) in mark or (j, i) in mark
            self.arrow(pts[i], pts[j], color=self.hue(mark_hue).base if hot else edge, sw=2.4 if hot else sw, end='none', z=0)
        out = []
        for k, (cx, cy) in enumerate(pts):
            H = self.hue(hues[k] if hues else hue)
            st = ('ellipse;html=1;fillColor=%s;strokeColor=%s;strokeWidth=1.1;spacing=0;' % (H.mid, H.deep)
                  + self._fstyle(fs or r * 1.0, False, False, self.ink))
            out.append(self._v(labels[k] if labels else '', st, cx - r, cy - r, 2 * r, 2 * r, role='deco', grp=g, z=2))
        return out

    def tree(self, spec, x, y, w, h, box_w=None, box_h=None, hues=None, fs=None, orient='h', r=None):
        """Tidy tree / taxonomy.  spec = (label, [children...]) nested; orient 'h' grows to the right, 'v' downwards."""
        fs = fs or self.fs_s
        levels = []

        def walk(node, depth):
            lab, kids = (node, []) if isinstance(node, str) else (node[0], list(node[1]) if len(node) > 1 else [])
            while len(levels) <= depth:
                levels.append([])
            me = dict(label=lab, depth=depth, kids=[walk(k, depth + 1) for k in kids])
            levels[depth].append(me)
            return me

        root = walk(spec, 0)
        leaves = []

        def place(n):
            if not n['kids']:
                n['pos'] = len(leaves)
                leaves.append(n)
            else:
                for kdd in n['kids']:
                    place(kdd)
                n['pos'] = (n['kids'][0]['pos'] + n['kids'][-1]['pos']) / 2.0
        place(root)
        D, Lf = len(levels), max(1, len(leaves))
        across = (h if orient == 'h' else w) / Lf
        box_h = box_h or min(fs * 2.3, across * 0.78)
        box_w = box_w or (w if orient == 'h' else h) / D * 0.72
        boxes = {}

        def draw(n):
            hu = (hues[n['depth'] % len(hues)] if hues else n['depth'])
            if orient == 'h':
                bx, by = x + n['depth'] * (w - box_w) / max(1, D - 1), y + (n['pos'] + 0.5) * across - box_h / 2
                b = self.box(bx, by, box_w, box_h, n['label'], hue=hu, fs=fs, r=r, bold=n['depth'] == 0, long_ok=True)
            else:
                bw = min(box_w * 1.6, across * 0.86)
                bx, by = x + (n['pos'] + 0.5) * across - bw / 2, y + n['depth'] * (h - box_h) / max(1, D - 1)
                b = self.box(bx, by, bw, box_h, n['label'], hue=hu, fs=fs, r=r, bold=n['depth'] == 0, long_ok=True)
            boxes[id(n)] = b
            for kdd in n['kids']:
                c = draw(kdd)
                if orient == 'h':
                    self.link(b, c, route='hvh', src='right', dst='left', end='none', sw=1.1, color='#555555')
                else:
                    self.link(b, c, route='vhv', src='bottom', dst='top', end='none', sw=1.1, color='#555555')
            return b
        return draw(root)

    def timeline(self, x, y, w, events, hue=0, fs=None, tick=7, sw=2.0, above=True):
        """Horizontal time axis.  events = [(position 0..1, label, sub-label or '')]."""
        fs = fs or self.fs_s
        H = self.hue(hue)
        self.arrow((x, y), (x + w, y), color=H.deep, sw=sw, end='block')
        for i, ev in enumerate(events):
            px = x + ev[0] * w
            self._v('', 'ellipse;html=1;fillColor=%s;strokeColor=#ffffff;strokeWidth=1.5;' % H.base, px - tick, y - tick,
                    2 * tick, 2 * tick, role='deco', z=2)
            up = above if len(ev) < 4 else ev[3]
            ref = Box(self, px - tick, y - tick, 2 * tick, 2 * tick)
            self.note(ev[1], ref, 'above' if up else 'below', 5, fs, color=self.ink, bold=True)
            if len(ev) > 2 and ev[2]:
                self.note(ev[2], ref, 'below' if up else 'above', 5, fs, color=self.mute, italic=True)

    def cycle(self, cx, cy, radius, labels, node_w=None, node_h=None, hues=None, fs=None, start=-90, clockwise=True, **kw):
        """Circular process (action-research cycle, PDCA, life cycle).  Returns the node boxes."""
        fs = fs or self.fs
        n = len(labels)
        node_h = node_h or fs * 2.4
        out = []
        for i, lab in enumerate(labels):
            a = math.radians(start + (360.0 / n) * i * (1 if clockwise else -1))
            nw = node_w or text_size(lab, fs, self.lfont)[0] + 26
            out.append(self.box(cx + radius * math.cos(a) - nw / 2, cy + radius * math.sin(a) - node_h / 2, nw, node_h, lab,
                                hue=hues[i] if hues else i, fs=fs, r=node_h / 2, **kw))
        for i in range(n):
            a, b = out[i], out[(i + 1) % n]
            p, q = _edge_pt(a, b.c), _edge_pt(b, a.c)
            mx, my = (p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy
            d = math.hypot(mx, my) or 1.0
            self.arrow(p, (cx + mx / d * radius * 1.02, cy + my / d * radius * 1.02), q, curved=True, sw=self.arrow_w)
        return out

    def stack(self, x, y, w, texts, h=None, gap=22, arrows=True, **kw):
        """Vertical column of boxes joined by arrows (participant flow, protocol steps).  h = one height or a list."""
        out, cy = [], y
        for i, tx in enumerate(texts):
            hh = h[i] if isinstance(h, (list, tuple)) else (h or self.fs * 2.6)
            out.append(self.box(x, cy, w, hh, tx, long_ok=True, **kw))
            cy += hh + gap
        if arrows:
            self.chain(out)
        return out

    def tf(self, x, y, w, h, num, den, **kw):
        """Transfer-function block: numerator over denominator."""
        lab = ('<div style="display:inline-block;border-bottom:1.3px solid #111;padding:0 6px 1px 6px">%s</div><br>%s'
               % (num, den))
        return self.box(x, y, w, h, lab, r=0, **kw)

    def legend(self, x, y, items, cols=None, frame='dashed', fs=None, title=None, row_h=None, sw_w=None, gap=14, pad=10):
        """Legend.  items = [(kind, colour or hue index, label)]; kind = box | pill | dot | line | dash | arrow | hatch."""
        fs = fs or self.fs_s
        row_h = row_h or fs * 1.75
        sw_w = sw_w or fs * 2.0
        cols = cols or len(items)
        g = self.group()
        widths = [sw_w + 6 + text_size(it[2], fs, self.lfont)[0] + gap for it in items]
        colw = [max(widths[i] for i in range(c, len(items), cols)) for c in range(cols)]
        rows = int(math.ceil(len(items) / float(cols)))
        W_ = sum(colw) + 2 * pad - gap
        top = y + pad + (fs * 1.5 if title else 0)
        H_ = top - y + rows * row_h + pad - (row_h - fs * 1.2) / 2
        if frame:
            self._v('', 'rounded=0;html=1;fillColor=#ffffff;strokeColor=#333333;strokeWidth=1.1;%s'
                    % ('dashed=1;dashPattern=4 3;' if frame == 'dashed' else ''), x, y, W_, H_, role='node', grp=g, fill='#ffffff')
        if title:
            self.t(title, x + pad, y + pad - 2, W_ - 2 * pad, fs * 1.4, fs=fs, bold=True, align='left', grp=g)
        for i, (kind, col, lab) in enumerate(items):
            c = self.hue(col) if not (isinstance(col, str) and col.startswith('#')) else Hue(col)
            cx = x + pad + sum(colw[:i % cols])
            cy = top + (i // cols) * row_h
            mh = fs * 0.95
            my = cy + (row_h - mh) / 2 - (row_h - fs * 1.2) / 2
            if kind in ('box', 'pill', 'hatch'):
                st = ('rounded=1;absoluteArcSize=1;arcSize=%s;html=1;fillColor=%s;strokeColor=%s;strokeWidth=1;%s'
                      % (_num(mh if kind != 'box' else 3), c.soft if kind != 'box' else c.base, c.deep,
                         'fillStyle=hatch;' if kind == 'hatch' else ''))
                self._v('', st, cx, my, sw_w, mh, role='deco', grp=g)
            elif kind == 'dot':
                self._v('', 'ellipse;html=1;fillColor=%s;strokeColor=%s;' % (c.base, c.deep), cx + sw_w / 2 - mh / 2, my, mh,
                        mh, role='deco', grp=g)
            else:
                self.arrow((cx, my + mh / 2), (cx + sw_w, my + mh / 2), color=c.base, sw=2.0, dashed=kind == 'dash',
                           end='block' if kind == 'arrow' else 'none')
            self.t(lab, cx + sw_w + 6, my - 2, colw[i % cols] - sw_w - 6, mh + 4, fs=fs, align='left', grp=g, long_ok=True,
                   color='#111111' if frame else None)
        return Box(self, x, y, W_, H_)

    def scatter(self, x, y, w, h, xs, ys, color=None, r=2.4, xlim=None, ylim=None, hues=None, grp=None):
        """Points of real values inside the rectangle (measured against predicted, an embedding, a calibration plot)."""
        xl, xh = xlim or (min(xs), max(xs))
        yl, yh = ylim or (min(ys), max(ys))
        for i, (a, b) in enumerate(zip(xs, ys)):
            c = self.hue(hues[i]).base if hues else (color or self.hues[0].base)
            px, py = x + (a - xl) / ((xh - xl) or 1.0) * w, y + h - (b - yl) / ((yh - yl) or 1.0) * h
            self._v('', 'ellipse;html=1;fillColor=%s;strokeColor=none;' % c, px - r, py - r, 2 * r, 2 * r, role='deco')
        return Box(self, x, y, w, h)

    def ribbon(self, x, y, w, h, labels, hues=None, fs=None, solid=True, gap=3):
        """Row of interlocking chevrons: the stages of the paper at a glance, above the panels that detail them."""
        n, tip = len(labels), h * 0.34
        cw = (w + (n - 1) * (tip - gap)) / n
        fs = fs or self.fs
        g = self.group()
        out = []
        for i, lab in enumerate(labels):
            H = self.hue(hues[i] if hues else i)
            fill = H.base if solid else H.soft
            fc = ink_on(fill) if solid else '#111111'
            st = ('shape=step;perimeter=stepPerimeter;fixedSize=1;size=%s;html=1;whiteSpace=wrap;fillColor=%s;strokeColor=%s;'
                  'strokeWidth=1.1;spacingLeft=%s;' % (_num(tip), fill, H.deep, _num(tip * 0.5))
                  + self._fstyle(fs, True, False, fc, self.lfont))
            out.append(self._v(lab, st, x + i * (cw - tip + gap), y, cw, h, role='node', fs=fs, grp=g, fill=fill, bold=True,
                               fc=fc, long_ok=True))
        return out

    def taxonomy(self, x, y, w, root, groups, hues=None, fs=None, gap=12, vgap=6, item_h=None, head_h=None,
                 root_fill='#1f2a44'):
        """Classification figure: a root box, one coloured header per branch and the branch's items listed under it.
        groups = [(branch title, [item, ...]), ...].  Returns (root box, header boxes, lowest y)."""
        fs = fs or self.fs_s
        n = len(groups)
        cw = (w - gap * (n - 1)) / n
        head_h = head_h or fs * 2.9
        item_h = item_h or fs * 2.5
        rw = min(w, text_size(root, self.fs, self.tfont, True)[0] + 44)
        rb = self.box(x + (w - rw) / 2, y, rw, self.fs * 2.4, root, fill=root_fill, stroke=root_fill, bold=True, r=4,
                      title=True, long_ok=True)
        bus, top = rb.b + 12, rb.b + 26
        heads, low = [], top
        for i, (title, items) in enumerate(groups):
            H = self.hue(hues[i] if hues else i)
            cx = x + i * (cw + gap)
            hb = self.box(cx, top, cw, head_h, title, hue=H, solid=True, bold=True, r=3, fs=fs, long_ok=True)
            self.line((hb.cx, bus), hb.top, color='#555555', sw=1.2, z=0)
            yy = hb.b + vgap
            for it in items:
                self.box(cx + 14, yy, cw - 14, item_h, it, fill=H.pale, stroke=H.base, sw=1.0, r=3, fs=fs, long_ok=True)
                self.line((cx + 5, yy + item_h / 2), (cx + 14, yy + item_h / 2), color=H.base, sw=1.2, z=0)
                yy += item_h + vgap
            if items:
                self.line((cx + 5, hb.b), (cx + 5, yy - vgap - item_h / 2), color=H.base, sw=1.2, z=0)
            heads.append(hb)
            low = max(low, yy)
        self.line(rb.bottom, (rb.cx, bus), color='#555555', sw=1.2, z=0)
        self.line((heads[0].cx, bus), (heads[-1].cx, bus), color='#555555', sw=1.2, z=0)
        return rb, heads, low

    def container(self, x, y, w, h, fill='none', stroke='none', sw=1.5, r=0, dashed=False, name='', extra=''):
        """Bare container for a panel treatment of your own: draw its title and decoration yourself inside `with`."""
        st = ('html=1;whiteSpace=wrap;container=1;collapsible=0;recursiveResize=0;'
              + ('rounded=1;absoluteArcSize=1;arcSize=%s;' % _num(2 * r) if r else 'rounded=0;')
              + 'fillColor=%s;strokeColor=%s;strokeWidth=%s;' % (fill, stroke, _num(sw))
              + ('dashed=1;dashPattern=5 4;' if dashed else '') + extra)
        p = self._v('', st, x, y, w, h, role='container', z=-1, fill=None if fill == 'none' else fill, title=name)
        p.inner = p.pad(12)
        return p

    def raw(self, style, x, y, w, h, value='', role='node', **kw):
        """Any draw.io style string, for a shape that this library has no call for."""
        return self._v(value, style, x, y, w, h, role=role, **kw)

    # ------------------------------------------------------------------ icons
    def icon(self, name, x, y, h=None, w=None, color=None, fill='#ffffff', label=None, lfs=None, where='below'):
        """Built-in vector icon by name (see ICONS / `python p2d.py icons`).  Give h (or w); the aspect ratio is kept."""
        if name not in ICONS:
            near = difflib.get_close_matches(name, list(ICONS), 6, 0.5)
            raise KeyError('no icon %r; close: %s; list them with icons()' % (name, ', '.join(near) or '-'))
        _, key, aspect = _icon(name)
        if h is None and w is None:
            h = self.fs * 2.6
        if h is None:
            h = w / aspect
        if w is None:
            w = h * aspect
        tpl = next(v for k, v in _ICON_FAMILY.items() if key.startswith(k))
        st = 'shape=mxgraph.%s;html=1;%s' % (key, tpl.format(c=color or self.hues[0].deep, f=fill))
        b = self._v('', st, x, y, w, h, role='image')
        if label:
            self.note(label, b, where, 4, lfs or self.fs_s, color=self.ink, long_ok=True)
        return b

    def picture_box(self, x, y, w, h, label, icon=None, img=None, side='left', hue=None, pic=None, fs=None, **kw):
        """White rounded box that holds an icon or a picture plus a short label (side = left | top)."""
        b = self.box(x, y, w, h, '', hue=hue, **kw)
        fs = fs or self.fs
        if side == 'left':
            ph = pic or h * 0.62
            pb = (self.icon(icon, x + 10, y + (h - ph) / 2, h=ph) if icon else self.img(img, x + 10, y + (h - ph) / 2, h=ph,
                                                                                         border='#9aa3ad'))
            self.t(label, pb.r + 6, y + 2, x + w - pb.r - 12, h - 4, fs=fs)
        else:
            ph = pic or h * 0.5
            lh = text_size(label, fs, self.lfont, wrap=w - 12)[1] + 4
            top = y + (h - ph - lh) / 3
            if icon:
                a = _icon(icon)[2]
                self.icon(icon, x + (w - ph * a) / 2, top, h=ph)
            else:
                pw = min(w - 16, ph * 2.4)
                self.img(img, x + (w - pw) / 2, top, w=pw, border='#9aa3ad')
            self.t(label, x + 6, y + h - lh - (h - ph - lh) / 3, w - 12, lh, fs=fs)
        return b

    # ------------------------------------------------------------------ output
    def xml(self):
        """The figure as an uncompressed draw.io document."""
        byid = {it['id']: it for it in self.items if it['kind'] == 'v'}
        cells = []
        order = sorted(range(len(self.items)), key=lambda i: (self.items[i]['z'], i))
        q = {'"': '&quot;'}
        lock = 'movable=0;resizable=0;rotatable=0;deletable=0;editable=0;connectable=0;'
        if self.bg.lower() not in ('#ffffff', '#fff', 'none'):       # painted canvas, so that the PDF carries it too
            extent = ('<mxCell id="p0" value="" style="rounded=0;fillColor=%s;strokeColor=none;p2d=bg..;%s" vertex="1" parent="1">'
                      '<mxGeometry width="%d" height="%d" as="geometry"/></mxCell>' % (self.bg, lock, self.W, self.H))
        else:                                                         # two corner marks keep the export at W x H
            extent = ''.join('<mxCell id="p0%d" value="" style="rounded=0;fillColor=none;strokeColor=none;p2d=bg..;%s" vertex="1" '
                             'parent="1"><mxGeometry x="%d" y="%d" width="1" height="1" as="geometry"/></mxCell>'
                             % (n, lock, cx, cy) for n, (cx, cy) in enumerate(((0, 0), (self.W - 1, self.H - 1))))
        for i in order:
            it = self.items[i]
            if it['kind'] == 'v':
                px, py = (byid[it['parent']]['x'], byid[it['parent']]['y']) if it['parent'] in byid else (0.0, 0.0)
                cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%s" y="%s" width="%s" '
                             'height="%s" as="geometry"/></mxCell>'
                             % (it['id'], _xesc(it['value'], q), _xesc(it['style'] + 'p2d=%s.%s.%s;' % (
                                 it['role'], '' if it['grp'] is None else it['grp'], 'L' if it['long_ok'] else ''), q),
                                it['parent'], _num(it['x'] - px),
                                _num(it['y'] - py), _num(it['w']), _num(it['h'])))
            else:
                ex, ey = (byid[it['parent']]['x'], byid[it['parent']]['y']) if it['parent'] in byid else (0.0, 0.0)
                pts, st = [(a - ex, b - ey) for a, b in it['pts']], it['style']
                attr = ''
                if it['src']:
                    attr += ' source="%s"' % it['src']
                    st += 'exitX=%.4f;exitY=%.4f;exitDx=0;exitDy=0;exitPerimeter=0;' % (
                        (1 - it['sx'][0]) if it['src'] in self._flipped else it['sx'][0], it['sx'][1])
                if it['dst']:
                    attr += ' target="%s"' % it['dst']
                    st += 'entryX=%.4f;entryY=%.4f;entryDx=0;entryDy=0;entryPerimeter=0;' % (
                        (1 - it['dx'][0]) if it['dst'] in self._flipped else it['dx'][0], it['dx'][1])
                geo = '<mxGeometry relative="1" as="geometry"><mxPoint x="%s" y="%s" as="sourcePoint"/><mxPoint x="%s" y="%s" ' \
                      'as="targetPoint"/>' % (_num(pts[0][0]), _num(pts[0][1]), _num(pts[-1][0]), _num(pts[-1][1]))
                if len(pts) > 2:
                    geo += '<Array as="points">%s</Array>' % ''.join('<mxPoint x="%s" y="%s"/>' % (_num(a), _num(b))
                                                                      for a, b in pts[1:-1])
                cells.append('<mxCell id="%s" style="%s" edge="1" parent="%s"%s>%s</mxGeometry></mxCell>'
                             % (it['id'], _xesc(st + 'p2d=e.%s.;' % ('' if it['grp'] is None else it['grp']), q), it['parent'],
                                attr, geo))
        return ('<mxfile host="app.diagrams.net" agent="p2d %s"><diagram name="%s" id="p2d"><mxGraphModel dx="%d" dy="%d" '
                'grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" '
                'pageWidth="%d" pageHeight="%d" background="%s" math="0" shadow="0"><root><mxCell id="0"/>'
                '<mxCell id="1" parent="0"/>%s%s</root></mxGraphModel></diagram></mxfile>'
                % (__version__, _xesc(self.name, q), self.W, self.H, self.W, self.H, self.bg, extent, ''.join(cells)))

    def save(self, base, formats=('pdf', 'png'), dpi=600, lint=True, history=True, strict=False, quiet=False):
        """Write base.drawio, export the formats (pdf, png, svg, tiff, jpg) with draw.io, lint, log the look.
        PNG/TIFF are rendered at `dpi` for the figure's printed width."""
        base = os.path.splitext(base)[0] if base.lower().endswith('.drawio') else base
        self._path = os.path.abspath(base)
        os.makedirs(os.path.dirname(os.path.abspath(base)) or '.', exist_ok=True)
        src = base + '.drawio'
        with open(src, 'w', encoding='utf-8') as fh:
            fh.write(self.xml())
        exe = find_drawio()
        made = [src]
        scale = dpi * (self.print_mm / 25.4) / self.W
        if exe is None and formats:
            _say('draw.io desktop not found: wrote %s only. Install it (or set DRAWIO=path) and run save() again, or open '
                  'the file and use File > Export.' % src)
        elif formats:
            need_png = any(f in formats for f in ('png', 'tiff', 'tif', 'jpg'))
            for fmt in [f for f in formats if f in ('pdf', 'svg')] + (['png'] if need_png else []):
                out = '%s.%s' % (base, fmt)
                args = [exe, '-x', '-f', fmt, '-o', out]
                if fmt == 'pdf':          # draw.io counts 100 px to the inch: scale the page to the printed width
                    args += ['--crop', '-s', '%.4f' % (self.print_mm / 25.4 * 100.0 / self.W)]
                elif fmt == 'png':
                    args += ['-s', '%.3f' % scale, '-b', '0']
                res = subprocess.run(args + [src], capture_output=True, text=True, timeout=300)
                if res.returncode or not os.path.exists(out):
                    _say('export %s failed: %s' % (fmt, (res.stderr or res.stdout)[-300:]))
                else:
                    made.append(out)
            png = base + '.png'
            if os.path.exists(png) and Image is not None:
                im = Image.open(png)
                im.load()
                rgb = Image.new('RGB', im.size, self.bg if self.bg.startswith('#') else '#ffffff')
                rgb.paste(im, mask=im.split()[3] if im.mode == 'RGBA' else None)
                rgb.save(png, dpi=(dpi, dpi), optimize=True)
                if 'tiff' in formats or 'tif' in formats:
                    rgb.save(base + '.tiff', compression='tiff_lzw', dpi=(dpi, dpi))
                    made.append(base + '.tiff')
                if 'jpg' in formats:
                    rgb.save(base + '.jpg', quality=95, dpi=(dpi, dpi))
                    made.append(base + '.jpg')
        issues = self.lint() if lint else []
        if not quiet:
            _say('%s: %dx%d px = %.0fx%.0f mm; %s / %s / %s / %s; label %.1f pt; files: %s'
                  % (os.path.basename(base), self.W, self.H, self.print_mm, self.H / self.W * self.print_mm, self.layout,
                     self.S['panel'], self.palette_name, self.font_name, self.fs * self.k,
                     ', '.join(os.path.basename(p) for p in made)))
            if lint:
                _say(report(issues))
        if history:
            _log_look(self, base)
        if strict and any(i[0] == 'E' for i in issues):
            raise RuntimeError('lint errors: fix them or call save(strict=False)')
        return issues

    # ------------------------------------------------------------------ quality
    def lint(self, max_words=6, sparse=0.16, crowded=0.86):
        """Quality checks.  Returns [(level, code, message)], level E = must fix, W = fix unless deliberate, I = note."""
        return _lint(self._elements(), self.W, self.H, self.k, self.J, max_words, sparse, crowded,
                     look=(self.layout, self.S['panel'], self.palette_name, getattr(self, '_path', None)), bg=self.bg)

    def _elements(self):
        els = []
        for it in self.items:
            if it['kind'] == 'v':
                els.append(dict(kind='v', id=it['id'], box=(it['x'], it['y'], it['w'], it['h']), ink=_ink(it),
                                text=_plain(it['value']).strip(),
                                fs=it['fs'], role=it['role'], grp=it['grp'], fill=it['fill'], font=it['font'], bold=it['bold'],
                                long_ok=it['long_ok'], fc=it['fc'], title=it['title'], wrap='whiteSpace=wrap' in it['style'],
                                vertical='horizontal=0' in it['style'], style=it['style']))
            else:
                els.append(dict(kind='e', id=it['id'], pts=it['pts'], src=it['src'], dst=it['dst'], sw=it['sw'],
                                grp=it['grp'], head=it['head']))
        return els


# ------------------------------------------------------------------------------------------------ small geometry
def _num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def _anchor(name):
    return name if isinstance(name, str) else tuple(name)


def _along(pts, t):
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    goal, run = sum(seg) * t, 0.0
    for (a, b), L in zip(zip(pts, pts[1:]), seg):
        if run + L >= goal and L > 0:
            u = (goal - run) / L
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        run += L
    return pts[-1]


def _toward(p, q, d):
    L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0
    return (p[0] + (q[0] - p[0]) * d / L, p[1] + (q[1] - p[1]) * d / L)


def _edge_pt(box, toward):
    """Point where the line from the box centre to `toward` leaves the box."""
    cx, cy = box.c
    dx, dy = toward[0] - cx, toward[1] - cy
    if not dx and not dy:
        return (cx, cy)
    s = min((box.w / 2) / abs(dx) if dx else 1e9, (box.h / 2) / abs(dy) if dy else 1e9)
    return (cx + dx * s, cy + dy * s)


def _ink(it):
    """Rectangle that the glyphs of a free text really cover (its box is usually wider)."""
    x, y, w, h = it['x'], it['y'], it['w'], it['h']
    st = it['style']
    if it['role'] != 'text':                     # the rectangle that a diamond or an ellipse really fills
        k = 0.5 if st.startswith('rhombus') else (0.72 if st.startswith('ellipse') else 1.0)
        return (x + w * (1 - k) / 2, y + h * (1 - k) / 2, w * k, h * k)
    if not it['fs'] or not _plain(it['value']).strip():
        return (x, y, w, h)
    vert = 'horizontal=0' in st
    tw, th, _ = text_size(it['value'], it['fs'], it['font'], it['bold'], ((h if vert else w) - 2) if 'whiteSpace=wrap' in st else None)
    if vert:
        tw, th = th, tw
    tw, th = min(tw, w), min(th, h)
    ix = x if 'align=left' in st else (x + w - tw if 'align=right' in st else x + (w - tw) / 2)
    if vert:
        ix = x + (w - tw) / 2
    return (ix, y + (h - th) / 2, tw, th)


def _outline_pt(box, toward):
    """Point where the line from the centre of a shape to `toward` crosses its outline."""
    kind = getattr(box, 'kind', None)
    cx, cy = box.c
    dx, dy = toward[0] - cx, toward[1] - cy
    if kind == 'ellipse' and (dx or dy):
        s = 1.0 / math.hypot(dx / (box.w / 2), dy / (box.h / 2))
        return (cx + dx * s, cy + dy * s)
    if kind == 'diamond' and (dx or dy):
        s = 1.0 / (abs(dx) / (box.w / 2) + abs(dy) / (box.h / 2))
        return (cx + dx * s, cy + dy * s)
    return _edge_pt(box, toward)


def _inter(a, b):
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def _inside(a, b, tol=2.0):
    """a inside b."""
    return a[0] >= b[0] - tol and a[1] >= b[1] - tol and a[0] + a[2] <= b[0] + b[2] + tol and a[1] + a[3] <= b[1] + b[3] + tol


def _seg_hits(p, q, r):
    """Does segment p-q cross rectangle r = (x, y, w, h)?  Liang-Barsky clip."""
    x0, y0, x1, y1 = r[0], r[1], r[0] + r[2], r[1] + r[3]
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pp == 0:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                if t > t1:
                    return False
                t0 = max(t0, t)
            else:
                if t < t0:
                    return False
                t1 = min(t1, t)
    return t1 - t0 > 1e-6 and math.hypot(dx, dy) * (t1 - t0) > 3.0


# ------------------------------------------------------------------------------------------------ linter
def _lint(els, W, H, k, J, max_words=6, sparse=0.16, crowded=0.86, look=None, bg='#ffffff', empty=0.11):
    out = []
    V = [e for e in els if e['kind'] == 'v']
    E = [e for e in els if e['kind'] == 'e']
    min_pt = J.get('min_pt', 7)
    # 1 type size at print
    small = sorted({round(e['fs'] * k, 1) for e in V if e['text'] and e['fs'] and e['fs'] * k < min_pt - 0.06})
    if small:
        worst = [e for e in V if e['text'] and e['fs'] and e['fs'] * k < min_pt - 0.06]
        out.append(('E', 'font', '%d label(s) print below %.0f pt (smallest %.1f pt, e.g. "%s"); enlarge fs or draw less'
                    % (len(worst), min_pt, small[0], worst[0]['text'][:28])))
    if J.get('max_h') and H * k / PT_PER_MM > J['max_h'] + 0.5:
        out.append(('E', 'height', 'figure prints %.0f mm high; the limit is %.0f mm' % (H * k / PT_PER_MM, J['max_h'])))
    # 2 canvas bounds
    for e in V:
        x, y, w, h = e['box']
        if x < -1 or y < -1 or x + w > W + 1 or y + h > H + 1:
            out.append(('E', 'bounds', '"%s" lies outside the canvas (%.0f, %.0f, %.0f x %.0f)'
                        % (e['text'][:24] or e['role'], x, y, w, h)))
    # 3 text that does not fit its box
    for e in V:
        if not e['text'] or not e['fs'] or e['role'] == 'deco':
            continue
        x, y, w, h = e['box']
        bw, bh = (h, w) if e['vertical'] else (w, h)
        tw, th, n = text_size(e['text'], e['fs'], e['font'], e['bold'], (bw - 4) if e['wrap'] else None)
        if tw > bw + 3 or th > bh + 5:
            out.append(('W', 'overflow', '"%s" needs %.0f x %.0f px but its box is %.0f x %.0f' % (e['text'][:28], tw, th, bw, bh)))
    # 4 overlap of separate objects
    blocks = {}
    for e in V:
        if e['role'] in ('container', 'area') or (e['role'] == 'deco' and e['grp'] is None):
            continue
        key = ('g', e['grp']) if e['grp'] is not None else ('i', e['id'])
        b = blocks.get(key)
        x, y, w, h = e.get('ink') or e['box']
        if b is None:
            blocks[key] = dict(box=[x, y, x + w, y + h], text=e['text'], role=e['role'], ids={e['id']}, grp=e['grp'])
        else:
            b['box'] = [min(b['box'][0], x), min(b['box'][1], y), max(b['box'][2], x + w), max(b['box'][3], y + h)]
            b['ids'].add(e['id'])
            b['text'] = b['text'] or e['text']
            if e['role'] != 'text':
                b['role'] = e['role']
    B = list(blocks.values())
    for b in B:
        b['r'] = (b['box'][0], b['box'][1], b['box'][2] - b['box'][0], b['box'][3] - b['box'][1])
    seen = 0
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            a, b = B[i]['r'], B[j]['r']
            ov = _inter(a, b)
            if not ov or _inside(a, b) or _inside(b, a):
                continue
            share = ov / max(1.0, min(a[2] * a[3], b[2] * b[3]))
            if share > (0.10 if 'text' in (B[i]['role'], B[j]['role']) else 0.14):
                seen += 1
                if seen <= 12:
                    out.append(('W', 'overlap', '"%s" overlaps "%s" (%.0f%% of the smaller one)'
                                % (B[i]['text'][:22] or B[i]['role'], B[j]['text'][:22] or B[j]['role'], 100 * share)))
    if seen > 12:
        out.append(('W', 'overlap', '... and %d more overlaps' % (seen - 12)))
    # 5 arrows that run through objects
    hits = 0
    for e in E:
        if not e.get('head', True):
            continue               # rules, axes and guide lines are not connectors
        for b in B:
            if e['src'] in b['ids'] or e['dst'] in b['ids'] or b['r'][2] < 6 or b['r'][3] < 6:
                continue
            if e.get('grp') is not None and b.get('grp') == e['grp']:
                continue           # the arrow's own label
            r = (b['r'][0] + 3, b['r'][1] + 3, b['r'][2] - 6, b['r'][3] - 6)
            ends = (e['pts'][0], e['pts'][-1])
            if any(r[0] <= p[0] <= r[0] + r[2] and r[1] <= p[1] <= r[1] + r[3] for p in ends):
                continue           # the arrow starts or ends inside this object on purpose
            if any(_seg_hits(p, q, r) for p, q in zip(e['pts'], e['pts'][1:])):
                hits += 1
                if hits <= 10:
                    out.append(('W', 'cross', 'an arrow runs through "%s" near (%.0f, %.0f)'
                                % (b['text'][:24] or b['role'], b['r'][0], b['r'][1])))
                break
    if hits > 10:
        out.append(('W', 'cross', '... and %d more arrows through objects' % (hits - 10)))
    # 6 words
    total = 0
    for e in V:
        n = len(e['text'].split())
        total += n
        if n > max_words and not e['long_ok']:
            out.append(('W', 'words', 'label of %d words: "%s..."; a figure label is 1-%d words' % (n, e['text'][:34], max_words)))
    if total > 170:
        out.append(('W', 'words', '%d words in the figure; a method figure reads best under about 150' % total))
    # 7 density of every panel, and the largest empty area of the canvas
    cont = [e for e in V if e['role'] == 'container' and e['box'][2] > 60 and e['box'][3] > 60]
    marks = [b['r'] for b in B] + [e['box'] for e in V if e['role'] == 'area' or (e['role'] == 'deco' and e['grp'] is None
                                                                               and e['box'][2] * e['box'][3] > 9)]

    def grid(step):
        nx, ny = max(1, int(math.ceil(W / step))), max(1, int(math.ceil(H / step)))
        g = bytearray(nx * ny)
        for r in marks:
            for j in range(max(0, int(r[1] / step)), min(ny, int(math.ceil((r[1] + r[3]) / step)))):
                for i in range(max(0, int(r[0] / step)), min(nx, int(math.ceil((r[0] + r[2]) / step)))):
                    g[j * nx + i] = 1
        for e in E:
            for p, q in zip(e['pts'], e['pts'][1:]):
                n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1])) / (step / 2.0)) + 1
                for t in range(n + 1):
                    i, j = int((p[0] + (q[0] - p[0]) * t / n) / step), int((p[1] + (q[1] - p[1]) * t / n) / step)
                    if 0 <= i < nx and 0 <= j < ny:
                        g[j * nx + i] = 1
        return g, nx, ny

    fine = max(6.0, W / 200.0)
    g, nx, ny = grid(fine)
    for c in cont:
        if any(x is not c and _inside(x['box'], c['box'], 2) for x in cont):
            continue
        x0, y0, w, h = c['box']
        cells = [g[j * nx + i] for j in range(max(0, int(y0 / fine)), min(ny, int((y0 + h) / fine)))
                 for i in range(max(0, int(x0 / fine)), min(nx, int((x0 + w) / fine)))]
        share = sum(cells) / float(len(cells) or 1)
        name = c['title'] or 'panel at (%.0f, %.0f)' % (x0, y0)
        if share < sparse:
            out.append(('W', 'sparse', 'panel "%s" is only %.0f%% filled: add the mechanism or real data, or shrink it'
                        % (name[:30], 100 * share)))
        elif share > crowded:
            out.append(('W', 'crowded', 'panel "%s" is %.0f%% filled: give it room or move a part out' % (name[:30], 100 * share)))
    coarse = W / 48.0
    g, nx, ny = grid(coarse)
    best, heights = (0, 0, 0, 0, 0), [0] * nx
    for j in range(ny):                                   # largest rectangle of empty cells
        stack = []
        for i in range(nx + 1):
            if i < nx:
                heights[i] = 0 if g[j * nx + i] else heights[i] + 1
            cur = heights[i] if i < nx else 0
            start = i
            while stack and stack[-1][1] >= cur:
                start, hh = stack.pop()
                if hh * (i - start) > best[0]:
                    best = (hh * (i - start), start, j - hh + 1, i - start, hh)
            stack.append((start, cur))
    if best[0] * coarse * coarse > empty * W * H:
        out.append(('W', 'empty', 'an empty area of %.0f x %.0f px at (%.0f, %.0f), %.0f%% of the canvas: put content there '
                    'or cut the canvas' % (best[3] * coarse, best[4] * coarse, best[1] * coarse, best[2] * coarse,
                                           100.0 * best[0] * coarse * coarse / (W * H))))
    # 8 hairlines
    ml = J.get('min_line', 0.25)
    thin = [e for e in E if e['sw'] * k < ml - 0.01]
    if thin:
        out.append(('W', 'line', '%d line(s) print thinner than %.2f pt (thinnest %.2f pt)' % (len(thin), ml, min(e['sw'] for e in thin) * k)))
    # 9 text contrast
    lowc, canvas = 0, (bg if str(bg).startswith('#') else '#ffffff')
    fills = [e for e in V if e['fill'] and e['fill'] not in ('none', 'default') and e['role'] != 'text']
    for e in V:
        if not e['text'] or not e['fc']:
            continue
        bg = canvas
        if e['role'] != 'text' and e['fill'] and e['fill'] not in ('none', 'default'):
            bg = e['fill']
        else:
            best = None
            for f in fills:
                if f is not e and _inside(e['box'], f['box'], 3) and (best is None or f['box'][2] * f['box'][3] <
                                                                       best['box'][2] * best['box'][3]):
                    best = f
            if best is not None:
                bg = best['fill']
        try:
            if contrast(e['fc'], bg) < 3.0:
                lowc += 1
                if lowc <= 5:
                    out.append(('W', 'contrast', 'text "%s" (%s) is hard to read on %s' % (e['text'][:22], e['fc'], bg)))
        except Exception:
            pass
    # 10 same look as the last figure
    if look:
        here = os.path.dirname(look[3] or '')
        hist = [h for h in _history() if os.path.dirname(h.get('path', '')) != here][-3:]
        same = [h for h in hist if (h.get('panel'), h.get('palette')) == tuple(look[1:3])]
        if same:
            out.append(('W', 'repeat', 'same container treatment and palette as the recent figure "%s" of another paper: '
                        'give this paper its own look' % same[-1].get('name', '?')))
        elif hist and look[0] != 'free' and hist[-1].get('layout') == look[0] and hist[-1].get('panel') == look[1]:
            out.append(('I', 'repeat', 'same composition and container treatment as the previous figure "%s"'
                        % hist[-1].get('name', '?')))
    return out


def report(issues):
    if not issues:
        return 'lint: clean'
    n = {lv: sum(1 for i in issues if i[0] == lv) for lv in 'EWI'}
    lines = ['lint: %d error(s), %d warning(s), %d note(s)' % (n['E'], n['W'], n['I'])]
    lines += ['  [%s] %-8s %s' % i for i in sorted(issues, key=lambda i: 'EWI'.index(i[0]))]
    return '\n'.join(lines)


# ------------------------------------------------------------------------------------------------ look history
def _home():
    d = os.environ.get('P2D_HOME') or os.path.join(os.path.expanduser('~'), '.paper2drawio')
    return d


def _history():
    try:
        with open(os.path.join(_home(), 'history.json'), encoding='utf-8') as fh:
            return json.load(fh)
    except Exception:
        return []


def _log_look(fig, base):
    try:
        os.makedirs(_home(), exist_ok=True)
        hist = [h for h in _history() if h.get('path') != os.path.abspath(base)]
        hist.append(dict(date=time.strftime('%Y-%m-%d'), name=os.path.basename(base), path=os.path.abspath(base),
                         layout=fig.layout, style=fig.style, panel=fig.S['panel'], palette=fig.palette_name,
                         font=fig.font_name))
        with open(os.path.join(_home(), 'history.json'), 'w', encoding='utf-8') as fh:
            json.dump(hist[-200:], fh, indent=1)
    except Exception:
        pass


def propose(title='', field='', venue='generic', content='', n=3, recent=5):
    """Three different designs for one paper.  Each is a full set of independent choices (composition, container
    treatment, palette, type, corners, connectors, panel letters, data marks) worked out from the words of the paper,
    the venue and the looks of the last `recent` figures, which it avoids.  They are starting points: change any choice,
    or draw a treatment that is in none of the lists with container() and raw()."""
    import hashlib
    text = ' '.join((title, field, content)).lower()
    seed = int(hashlib.md5((title or field or 'figure').encode('utf-8')).hexdigest()[:8], 16)
    score = dict.fromkeys(LAYOUTS, 0.0)
    for key, lays in CONTENT.items():
        if key in text:
            for rank, lay in enumerate(lays):
                score[lay] += 3.0 - 0.7 * rank
    if not any(score.values()):
        for lay in ('pipeline', 'serpentine', 'stacked', 'branches', 'overview+zoom'):
            score[lay] = 1.0
    hist = _history()[-recent:]
    for age, h in enumerate(reversed(hist)):
        if h.get('layout') in score:
            score[h['layout']] -= 1.6 / (age + 1)
    order = sorted(LAYOUTS, key=lambda lay: (-score[lay], (seed >> (len(lay) % 9)) % 7, lay))
    order = ([lay for lay in order if score[lay] > 0] + [lay for lay in ('stacked', 'pipeline', 'overview+zoom')
                                                       if score[lay] <= 0])[:n]
    vkey = venue_key(venue)
    used_pal = [h.get('palette') for h in hist]
    used_pan = [h.get('panel') for h in hist]
    own = list(VENUE_PALETTES.get(vkey, []))
    rest = [p for p in PALETTES if p not in own]
    rest = rest[seed % len(rest):] + rest[:seed % len(rest)]
    pool = [p for p in own + rest if p not in used_pal] or own + rest
    strict = vkey in ('nature', 'scirep', 'science', 'cell', 'springer', 'plos', 'frontiers', 'lancet')
    fonts = ['times', 'serif_sans', 'georgia_sans', 'palatino', 'cambria', 'sans']
    arrows = ['#222222', 'hue0', '#444444', 'hue1']
    ends = ['block', 'classic', 'open']
    radii = [0, 4, 8, 14, 20]
    marks = [v for k, v in MARKS.items() if re.search(r'\b(?:%s)' % k, text)]
    out, taken = [], set()
    for i, lay in enumerate(order):
        opts = list(LAYOUTS[lay][1])
        opts = opts[(seed + i) % len(opts):] + opts[:(seed + i) % len(opts)]
        panel = next((p for p in opts if p not in used_pan and p not in taken), opts[0])
        taken.add(panel)
        pal = pool[(i * 2) % len(pool)] if i else pool[0]
        d = dict(layout=lay, panel=panel, palette=pal, journal=vkey,
                 font=JOURNALS[vkey]['font'] if strict else fonts[(seed + 2 * i) % len(fonts)],
                 r=radii[(seed + 3 * i) % len(radii)], arrow=arrows[(seed + i) % len(arrows)],
                 end=ends[(seed // 3 + i) % len(ends)],
                 letters=JOURNALS[vkey]['letters'] if lay in ('pipeline', 'serpentine', 'stacked', 'grid', 'overview+zoom',
                                                              'branches') else None, marks=marks)
        d['why'] = '%s: %s.%s' % (lay, LAYOUTS[lay][0], ' Recent figures used other compositions.' if hist else '')
        d['code'] = ("Fig(journal=%r, width='double', H=600, layout=%r, panel=%r, palette=%r, font=%r, r=%d, arrow=%r, "
                     "end=%r, letters=%r)" % (vkey, lay, panel, pal, d['font'], d['r'], d['arrow'], d['end'], d['letters']))
        out.append(d)
    return out


# ------------------------------------------------------------------------------------------------ draw.io
def find_drawio():
    cand = [os.environ.get('DRAWIO'), r'C:\Program Files\draw.io\draw.io.exe',
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs', 'draw.io', 'draw.io.exe'),
            '/Applications/draw.io.app/Contents/MacOS/draw.io', shutil.which('drawio'), shutil.which('draw.io'),
            '/usr/bin/drawio', '/opt/drawio/drawio', '/snap/bin/drawio']
    for c in cand:
        if c and os.path.isfile(c):
            return c
    return None


def lint_file(path, width_mm=180, journal='generic', max_words=6):
    """Lint an existing uncompressed .drawio file (one drawn by hand or by an older script)."""
    import xml.etree.ElementTree as ET
    root = ET.parse(path).getroot()
    model = root.find('.//mxGraphModel')
    if model is None:
        raise ValueError('compressed .drawio: in draw.io use File > Properties, untick Compressed, save again')
    cells = {c.get('id'): c for c in model.iter('mxCell')}

    def origin(c):
        x = y = 0.0
        p = cells.get(c.get('parent'))
        while p is not None and p.get('vertex') == '1':
            g = p.find('mxGeometry')
            x += float(g.get('x') or 0)
            y += float(g.get('y') or 0)
            p = cells.get(p.get('parent'))
        return x, y
    els, ext = [], []
    for c in cells.values():
        g = c.find('mxGeometry')
        style = c.get('style') or ''
        st = dict(kv.split('=', 1) for kv in style.split(';') if '=' in kv)
        tag = (st.get('p2d', '') + '..').split('.')
        grp = int(tag[1]) if tag[1].isdigit() else None
        if c.get('vertex') == '1' and g is not None:
            ox, oy = origin(c)
            x, y = float(g.get('x') or 0) + ox, float(g.get('y') or 0) + oy
            w, h = float(g.get('width') or 0), float(g.get('height') or 0)
            ext.append((x + w, y + h))
            if tag[0] == 'bg':
                continue
            value = c.get('value') or ''
            text = _plain(value).strip()
            unseen = st.get('fillColor', '') in ('none', '') and st.get('strokeColor', '') == 'none' and not text
            role = tag[0] or ('text' if style.startswith('text') else 'image' if 'shape=image' in style
                              else 'area' if unseen else 'node')
            fs = float(st.get('fontSize', 12)) if text and re.search(r'\w', text) else None   # marks such as an ellipsis are exempt
            font, bold = st.get('fontFamily', 'Helvetica'), int(st.get('fontStyle', 0) or 0) & 1 == 1
            els.append(dict(kind='v', id=c.get('id'), box=(x, y, w, h), text=text, fs=fs, role=role, grp=grp,
                            ink=_ink(dict(x=x, y=y, w=w, h=h, style=style, role=role, fs=fs, value=value, font=font, bold=bold)),
                            fill=st.get('fillColor'), font=font, bold=bold, long_ok=tag[2] == 'L',
                            fc=st.get('fontColor', '#000000'), title=text if role == 'container' else None,
                            wrap='whiteSpace=wrap' in style, vertical=st.get('horizontal') == '0', style=style))
        elif c.get('edge') == '1' and g is not None:
            pts = []
            ox, oy = origin(c)
            for p in g.iter('mxPoint'):
                if p.get('x') is not None and p.get('y') is not None:
                    pts.append((p.get('as') or 'm', (float(p.get('x')) + ox, float(p.get('y')) + oy)))
            mids = [p for a, p in pts if a == 'm']
            s = [p for a, p in pts if a == 'sourcePoint']
            t = [p for a, p in pts if a == 'targetPoint']
            if s and t:
                els.append(dict(kind='e', id=c.get('id'), pts=s + mids + t, src=c.get('source'), dst=c.get('target'),
                                sw=float(st.get('strokeWidth', 1)), grp=grp,
                                head=st.get('endArrow', 'classic') != 'none' or st.get('startArrow', 'none') != 'none'))
    V = [e for e in els if e['kind'] == 'v']
    for e in V:       # in a file drawn by hand, large boxes that hold other boxes act as containers
        if e['role'] == 'node' and 'p2d=' not in e['style'] and sum(
                1 for o in V if o is not e and _inside(o['box'], e['box'], 1)) >= 3:
            e['role'] = 'container'
            e['title'] = e['text']
    W = max([a for a, b in ext] or [1])
    H = max([b for a, b in ext] or [1])
    J = dict(JOURNALS.get(journal, JOURNALS['generic']))
    return _lint(els, W, H, width_mm * PT_PER_MM / W, J, max_words)


def _icon(name):
    """ICONS entry of a name; an unknown name fails with the nearest names instead of a bare KeyError."""
    if name not in ICONS:
        import difflib
        near = difflib.get_close_matches(name, list(ICONS), 6, 0.5) or sorted(n for n in ICONS if name[:3] in n)[:6]
        raise KeyError('no built-in icon "%s"; close names: %s. List them with: python p2d.py icons'
                       % (name, ', '.join(near) or 'none'))
    return ICONS[name]


def icons(group=None):
    """Names of the built-in icons, optionally of one group."""
    return sorted(n for n, v in ICONS.items() if group is None or v[0] == group)


# ------------------------------------------------------------------------------------------------ command line
def _sheet_icons(base):
    groups = sorted({v[0] for v in ICONS.values()})
    cols, cw, ch = 12, 100, 92
    rows = sum(int(math.ceil(len(icons(g)) / float(cols))) for g in groups)
    f = Fig(W=cols * cw + 40, H=rows * ch + len(groups) * 34 + 30, style='nature', palette='npg')
    y = 14
    for g in groups:
        f.t('%s  (%d)' % (g, len(icons(g))), 20, y, 600, 24, fs=17, bold=True, align='left')
        y += 30
        for i, name in enumerate(icons(g)):
            x, yy = 20 + (i % cols) * cw, y + (i // cols) * ch
            a = ICONS[name][2]
            h = 44 if a <= 1.6 else 44 * 1.6 / a
            f.icon(name, x + (cw - h * a) / 2, yy + (46 - h) / 2, h=h)
            f.t(name, x, yy + 50, cw, 18, fs=12)
        y += int(math.ceil(len(icons(g)) / float(cols))) * ch
    f.save(base, formats=('png',), dpi=120, lint=False, history=False, quiet=True)
    _say('wrote', base + '.png')


def _sheet_palettes(base):
    names = list(PALETTES)
    f = Fig(W=1200, H=len(names) * 44 + 30, style='nature')
    for i, n in enumerate(names):
        y = 16 + i * 44
        f.t(n, 20, y, 130, 32, fs=17, bold=True, align='left')
        for j, c in enumerate(PALETTES[n]):
            H = Hue(c)
            x = 160 + j * 128
            f.box(x, y, 46, 32, '', fill=H.base, stroke=H.deep, r=0)
            f.box(x + 46, y, 34, 32, '', fill=H.soft, stroke=H.deep, r=0)
            f.box(x + 80, y, 34, 32, '', fill=H.pale, stroke=H.deep, r=0)
    f.save(base, formats=('png',), dpi=120, lint=False, history=False, quiet=True)
    _say('wrote', base + '.png')


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    cmd = a[0] if a else 'help'
    if cmd == 'styles':
        for k, v in STYLES.items():
            _say('%-10s %-11s %-11s %s' % (k, v['palette'], v['font'], v['desc']))
    elif cmd == 'palettes':
        if len(a) > 1:
            _sheet_palettes(a[1])
        else:
            for k, v in PALETTES.items():
                _say('%-12s %s' % (k, ' '.join(v)))
    elif cmd == 'journals':
        for k, v in JOURNALS.items():
            _say('%-10s single %5.1f mm  1.5-col %5.1f  double %5.1f  max height %5.1f  min type %s pt  font %-10s letters %s'
                  % (k, v['single'], v['onehalf'], v['double'], v['max_h'], v['min_pt'], v['font'], v['letters']))
    elif cmd == 'icons':
        if len(a) > 1 and not a[1].startswith('-') and (os.sep in a[1] or '/' in a[1] or a[1].endswith('sheet')):
            _sheet_icons(a[1])
        else:
            for g in sorted({v[0] for v in ICONS.values()}):
                if len(a) < 2 or a[1] == g:
                    _say('%s: %s\n' % (g, ', '.join(icons(g))))
    elif cmd == 'propose':
        arg = a[1:] + [''] * 4
        ds = propose(arg[0], arg[1], arg[2] or 'generic', arg[3])
        if arg[2] and venue_key(arg[2]) == 'generic' and arg[2].lower() != 'generic':
            _say('Venue "%s" has no preset of its own: the generic one is used. Pass the publisher instead (%s).'
                 % (arg[2], ', '.join(k for k in JOURNALS if k != 'generic')))
        for i, d in enumerate(ds):
            _say('%d. %s\n   %s' % (i + 1, d['why'], d['code']))
        if ds and ds[0]['marks']:
            _say('Data marks that fit this paper:\n   ' + '\n   '.join(ds[0]['marks']))
        _say('Starting points only: change any choice, mix two of them, or draw your own treatment.')
    elif cmd == 'layouts':
        for k, v in LAYOUTS.items():
            _say('%-14s %s  [%s]' % (k, v[0], ', '.join(v[1])))
    elif cmd == 'api':
        import inspect
        for name, fn in [('Fig', Fig.__init__)] + [(n, f) for n, f in vars(Fig).items() if callable(f) and not n.startswith('_')]:
            sig = str(inspect.signature(fn)).replace('(self, ', '(').replace('(self)', '()')
            doc = ' '.join(((inspect.getdoc(Fig) if name == 'Fig' else inspect.getdoc(fn)) or '').split())
            _say('%s%s\n    %s\n' % (name if name == 'Fig' else 'f.' + name, sig, doc))
        for fn in (m, propose, venue_key, cmap, mix, tint, shade, readable, ink_on, text_size, union, lint_file, icons):
            _say('%s%s\n    %s\n' % (fn.__name__, inspect.signature(fn), ' '.join((inspect.getdoc(fn) or '').split())))
    elif cmd == 'history':
        for h in _history()[-15:]:
            _say('%s  %-13s %-9s %-11s %-11s %s' % (h.get('date'), h.get('layout'), h.get('panel'), h.get('palette'),
                                                      h.get('font'), h.get('name')))
    elif cmd == 'lint' and len(a) > 1:
        width = float(a[2]) if len(a) > 2 else 180.0
        _say(report(lint_file(a[1], width, a[3] if len(a) > 3 else 'generic')))
    else:
        _say('p2d %s\n  python p2d.py propose "<paper title>" "<field>" <venue> "<words on the method>"\n'
              '  python p2d.py layouts | styles | palettes [sheet] | journals | icons [group | path/sheet] | api | history\n'
              '  python p2d.py lint <file.drawio> [width_mm] [journal]' % __version__)


if __name__ == '__main__':
    main()
