# Journal figure specifications

The values in section 2 were read from the publishers' own author pages on 23 December 2026; the
address of each page is given. Publishers revise these pages, and individual journals of one
publisher can differ, so open the guide of the target journal before the final export. Section 1
lists the presets of `p2d.py` and says which of their values are read from a guide and which are
working defaults.

## 1. Presets in `p2d.py`

`Fig(journal=..., width='single' | 'onehalf' | 'double' | millimetres)`. Widths are in
millimetres, type sizes in points at the printed size. `min pt` is the size below which the
linter reports an error; `label pt` is the default label size.

| Preset | single | 1.5 | double | max height | min pt | label pt | min line (pt) | type | letters |
|---|---|---|---|---|---|---|---|---|---|
| `generic` | 85 | 130 | 180 | 230 | 6 | 7.5 | - | Times | (a) |
| `nature` | 89 | 120 | 183 | 170 | 5 | 6.5 | 0.25 | sans | a |
| `scirep` | 89 | 120 | 183 | 230 | 6 | 7 | 1.0 | sans | a |
| `science` | 57 | 121 | 184 | 230 | 5 | 7 | 0.5 | sans | A |
| `cell` | 85 | 114 | 174 | 200 | 6 | 7 | 0.5 | Arial | A |
| `ieee` | 88.9 | 133 | 182 | 220 | 8 | 9 | - | Times | (a) |
| `elsevier` | 90 | 140 | 190 | 240 | 7 | 7.5 | 0.1 | Times | (a) |
| `springer` | 84 | 129 | 174 | 234 | 8 | 8.5 | 0.3 | sans | a |
| `wiley` | 80 | 110 | 180 | 230 | 7 | 7.5 | - | Arial | (a) |
| `plos` | 132 | 132 | 190.5 | 222.3 | 8 | 8.5 | - | Arial | (A) |
| `mdpi` | 85 | 130 | 170 | 230 | 7 | 7.5 | - | Palatino | (a) |
| `acm` | 86.8 | 139.7 | 177.8 | 230 | 7 | 7.5 | - | Times | (a) |
| `frontiers` | 85 | 130 | 180 | 230 | 8 | 8.5 | 0.5 | Arial | (A) |
| `tandf` | 84 | 130 | 174 | 230 | 7 | 7.5 | 0.3 | Times | (a) |
| `lncs` | 122 | 122 | 122 | 190 | 6 | 7.5 | - | Times | (a) |
| `lancet` | 75 | 120 | 154 | 230 | 7 | 7.5 | - | sans | A |
| `thesis` | 150 | 150 | 150 | 220 | 8 | 9 | - | Times | (a) |

Working defaults, not stated by the publisher's pages that were read (confirm with the journal's
guide or measure the text block of a recent article):

- every value of `generic`, `lancet` and `thesis`, and the widths of `mdpi`, `tandf`, `lncs`
  and `scirep`;
- the 1.5-column widths of `ieee`, `springer`, `wiley`, `mdpi`, `frontiers` and `tandf`;
- the maximum heights of `science`, `elsevier`, `wiley`, `acm`, `mdpi`, `frontiers`, `tandf`,
  `lncs` and `scirep`;
- the minimum type sizes of `wiley`, `mdpi`, `acm`, `tandf` and `scirep`, and the type faces of
  `wiley`, `mdpi`, `acm` and `lncs` (taken from the journals' text faces);
- the `frontiers` line limit: the guide read on that date says lines "no smaller than two points
  wide", which is far heavier than published Frontiers figures; the preset warns below 0.5 pt.
  Follow the guide or the production editor if the point is raised.

`venue_key('IEEE Transactions on ...')` maps a publisher name, or a journal title that contains
one, to a preset; other names give `generic`, so pass the publisher's preset for them. To use other numbers pass them directly:
`Fig(width=140, label_pt=8, title_pt=9.5, small_pt=7)`.

## 2. What the publishers state

"Not stated" means that the pages listed for the entry do not give the value.

### Nature and the Nature research journals

- Widths: 89 mm single column, 183 mm double column, 120 to 136 mm for a column and a half.
  (The formatting guide gives 90 and 180 mm.)
- Height: a figure may be at most 170 mm high.
- Type: sans-serif, preferably Helvetica or Arial, one face throughout; Symbol for Greek. 5 pt
  minimum, 7 pt maximum; panel labels 8 pt bold, upright, lower-case a, b, c.
- Lines: 0.25 to 1 pt at final size.
- Files: vector AI, EPS or PDF for line art, with fonts embedded and text not outlined;
  photographs at 300 dpi or more (the figure guide's export checklist says 450).
- Colour: RGB recommended.
- https://www.nature.com/nature/for-authors/final-submission
- https://www.nature.com/nature/for-authors/formatting-guide
- https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/
- https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/

### Scientific Reports

- Widths and height: not stated.
- Type: a clear sans-serif face such as Helvetica, the same size in all figures; panel letters
  lower-case and bold in the size used elsewhere in the figure.
- Lines: no thinner than one point.
- Files: vector EPS or AI for line art; TIFF, JPEG or PSD for photographs, 300 dpi if possible.
- Colour: RGB or CMYK.
- https://www.nature.com/srep/author-instructions/submission-guidelines

### Science (AAAS)

- Widths: 5.7 cm (one column), 12.1 cm (two columns), 18.4 cm (three columns).
- Height: not stated.
- Type: sans-serif where possible, Helvetica preferred; about 7 pt and not smaller than 5 pt
  after reduction. Panel labels are capital letters, 10 pt bold, at the upper left.
- Lines: at least 0.5 pt at the final size.
- Files: at revision, vector PDF, EPS or AI preferred; raster TIFF at 300 dpi or more.
- https://www.science.org/content/page/instructions-preparing-initial-manuscript
- https://www.science.org/content/page/instructions-preparing-revised-manuscript

### Cell Press

- Widths: 8.5 cm (one column), 11.4 cm (1.5 columns), 17.4 cm (full width) in the two-column
  formats.
- Size: at most 16.5 by 20 cm; the figure must fit on one page.
- Type: Arial only, embedded; about 6 to 8 pt at print size. Panels are labelled with capital
  letters.
- Lines: 0.5 to 1.5 pt.
- Files: TIFF and PDF preferred; colour and greyscale at 300 dpi, black and white at 500 dpi,
  line art at 1000 dpi at print size; 20 MB or less.
- Colour: RGB.
- https://www.cell.com/information-for-authors/figure-guidelines

### IEEE journals and Transactions

- Widths: 3.5 in (88.9 mm, 21 picas) for one column, 7.16 in (182 mm, 43 picas) for two.
- Size: no larger than 7.16 by 8.8 in (182 by 220 mm).
- Type: Helvetica, Times New Roman, Arial, Cambria or Symbol, embedded; about 9 to 10 pt at full
  size. Parts are labelled (a), (b) and cited as Fig. 1(a).
- Lines: not stated.
- Files: PS, EPS, PDF, PNG or TIFF; colour and greyscale above 300 dpi, black-and-white line art
  above 600 dpi.
- https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/resolution-and-size/
- https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/file-formatting/

### Elsevier

- Widths: 90 mm single column, 140 mm for 1.5 columns, 190 mm double column or full width;
  30 mm minimum.
- Height: not stated.
- Type: Arial or Helvetica, Times or Times New Roman, Courier, Symbol, embedded; 7 pt for normal
  text and not below 6 pt for subscripts and superscripts.
- Lines: 0.10 to 1.5 pt.
- Files: EPS or PDF for vector art, TIFF or JPEG for raster; 300 dpi for halftones, 500 dpi for
  combination art, 1000 dpi for line art.
- Colour: RGB preferred.
- https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing
- https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-overview

### Springer journals

Read from the guide of one large-format journal; the wording is shared across Springer journals,
but check the target journal.

- Widths: 84 mm for a column of double-column text, 174 mm for full width in large-sized
  journals; 119 mm in small-sized journals.
- Height: at most 234 mm (large-sized), 195 mm (small-sized).
- Type: Helvetica or Arial; about 2 to 3 mm high (8 to 12 pt), consistent. Parts are labelled
  with lower-case letters a, b, c.
- Lines: at least 0.1 mm (0.3 pt).
- Files: EPS for vector graphics, TIFF for halftones; line art 1200 dpi, combination 600 dpi,
  halftone 300 dpi.
- Colour: RGB.
- https://link.springer.com/journal/521/submission-guidelines

### Springer LNCS proceedings

- Widths, height: not stated in the instructions (the text block of the template is about
  122 mm wide).
- Type: lettering not smaller than 6 pt (about 2 mm).
- Files: vector graphics for diagrams wherever possible; line drawings at 800 dpi at least,
  1200 preferred. Print is generally black and white.
- https://link.springer.com/series/558/information-for-authors-and-editors

### PLOS ONE

- Widths: 6.68 cm minimum, 19.05 cm maximum; 13.2 cm to match the text column.
- Height: at most 22.23 cm.
- Type: Arial, Times or Symbol only; 8 to 12 pt. Panels are lettered (A) or (a); all panels of a
  figure in one file.
- Files: TIFF or EPS only; 300 to 600 dpi; under 10 MB; TIFF flattened, LZW-compressed, without
  alpha channel.
- Colour: RGB or greyscale.
- https://journals.plos.org/plosone/s/figures

### Wiley

- Widths: 80 mm (small) and 180 mm (large).
- Height, type, lines: not stated.
- Files: line art as PDF or EPS at 600 dpi or more; images as PNG or TIFF at 300 dpi; under
  10 MB per file.
- https://authors.wiley.com/author-resources/Journal-Authors/Prepare/manuscript-preparation-guidelines.html/figure-preparation.html

### ACM (acmart formats)

- Widths: sigconf and sigplan 20.5 picas (86.8 mm) for one column and 42 picas (177.8 mm) for
  two; acmsmall 33 picas (139.7 mm); acmlarge 37.5 picas (158.8 mm).
- Height, type, lines: not stated; fonts embedded.
- Files: SVG, EPS, PDF, PNG, JPG or TIFF, above 300 dpi.
- https://authors.acm.org/proceedings/production-information/taps-image-specifications

### MDPI

- Widths, height, type size, lines: not stated; fonts embedded.
- Panels are labelled a, b, c, d and cited as Figure 3d.
- Files: TIFF, JPEG or PNG at a minimum of 600 dpi.
- https://www.mdpi.com/authors/layout

### Frontiers

- Widths: 85 mm for one column, 180 mm for two. A figure should not be longer than one page.
- Type: not smaller than 8 pt at actual size. Panels are labelled (A), (B), (C) in bold capitals.
- Lines: the guide says no smaller than two points wide (see the note in section 1).
- Files: TIFF or JPEG, EPS on acceptance; 300 dpi at final size; RGB.
- https://www.frontiersin.org/guidelines/author-guidelines

### Taylor & Francis

- Widths, height: not stated (a figure should fit a column or a page).
- Type: Times, Helvetica, Arial and Symbol, embedded; one size kept throughout. Parts are cited
  as Figure 1(a), Figure 1(b).
- Lines: at least 0.3 pt.
- Files: EPS recommended for line art; colour photographs 300 dpi, greyscale 600 dpi, line art
  1200 dpi, combination 600 dpi.
- https://authorservices.taylorandfrancis.com/publishing-your-research/making-your-submission/submit-electronic-artwork/

### The Lancet, NEJM, JAMA

None of the three states figure widths or line weights; The Lancet and NEJM redraw figures
in-house, so supply clean, editable vector files.

- The Lancet: graphs as editable EPS, PDF, SVG or AI; photographs at 300 dpi.
  https://www.thelancet.com/pb/assets/raw/Lancet/authors/artwork-guidelines.pdf
- NEJM: data graphics as editable vector files (AI, EPS, PDF, SVG); photographs at 300 ppi or
  more. https://www.nejm.org/author-center/new-manuscripts
- JAMA: at most four panels per figure; graphs as AI, EPS or PDF; illustrations and photographs
  at 350 ppi or more, line drawings at 600 ppi or more.
  https://jamanetwork.com/journals/jama/pages/instructions-for-authors

## 3. Choosing the export

`f.save(base, formats=('pdf', 'png', 'tiff'), dpi=600)` writes the vector PDF and renders PNG and
TIFF at the given resolution for the printed width of the figure.

| The journal wants | Give |
|---|---|
| vector art (most publishers, for diagrams) | the PDF; it keeps text as text and lines as lines |
| TIFF or EPS only (PLOS) | TIFF at 600 dpi; it is LZW-compressed and has no alpha channel |
| a raster at a stated resolution | PNG or TIFF with `dpi=` set to the line-art value (600 to 1200) |
| an editable source on acceptance | the PDF and the `.drawio` file; draw.io also exports SVG, and the PDF opens in any vector editor for an EPS |

A figure that embeds photographs (`img`) is "combination art" in the publishers' terms: export at
600 dpi unless the guide says otherwise.
