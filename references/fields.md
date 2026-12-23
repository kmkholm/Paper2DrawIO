# Figure conventions by field

Each field has figure habits that its reviewers take for granted. A figure that ignores them looks
foreign even when it is well drawn. Find the field of the paper below, take the conventions, and
then make the design choices that the conventions leave open. Where a reporting standard
prescribes a figure, follow the current version of the standard itself; the notes here only say
that it exists and what the figure contains.

## Contents

1. Machine learning, vision, language and speech models
2. Networks, Internet of Things, security, distributed systems, software
3. Electrical, control, signal and communication engineering
4. Mechanical, civil, manufacturing and energy engineering
5. Chemistry, chemical engineering and materials
6. Biology, biomedicine and laboratory protocols
7. Medicine, clinical research and public health
8. Psychology, education, management and the social sciences
9. Linguistics, corpus studies and the humanities
10. Environment, agriculture and earth sciences
11. Economics, finance and business
12. Reviews in any field

## 1. Machine learning, vision, language and speech models

- Readers expect to see the data change form: input sample, representation with its shape,
  the new module opened up, output with real class names or values.
- Tensors are drawn as cuboids, stacks of maps or cell matrices with their shapes beside them;
  attention and similarity as heat-maps; text as token strips; sequences as rows of cells.
- Operators are small circles (+, ×, concatenation); frozen and trained parts are distinguished
  by fill or hatch, and the distinction is labelled in place.
- The training signal (losses) is drawn apart from the forward path, usually dashed.
- Compositions that suit: `serpentine`, `overview+zoom`, `branches` for multi-modal models,
  `tower` for deep stacks in a single column.
- Colour usually encodes the module or the modality. Type is Times in IEEE and Elsevier venues,
  sans-serif in Nature-family and Springer venues.
- Avoid: a row of named boxes with nothing inside them; invented tensor shapes; a neural-network
  doodle that does not correspond to the model.

## 2. Networks, Internet of Things, security, distributed systems, software

- Readers expect the machines and what travels between them: devices, gateways, servers,
  ledgers, with the protocol or the message named on each link.
- Layered architectures are drawn as tiers (device, edge, cloud; perception, network,
  application). Protocols between two or three parties are drawn as lanes or as a message
  sequence with time running downwards.
- Threat models show the adversary, the asset and the point of attack; trust boundaries are
  dashed outlines.
- Testbeds show the real topology and the real equipment, by icon or photograph, with addresses,
  link rates or versions where the paper states them.
- Software designs follow UML where the venue expects it (component, sequence, state diagrams);
  business processes follow BPMN.
- Icons from one family (the built-in computing and network groups) in white boxes; colour
  encodes the tier or the party.
- Avoid: clip-art from mixed sources; clouds and padlocks as decoration; links without labels.

## 3. Electrical, control, signal and communication engineering

- Block diagrams use the standard symbols: rectangles for transfer functions, circles for
  summing junctions with signs, dots at take-off points, signals named on the lines in italic.
  Forward path left to right, feedback underneath, returning right to left.
- Circuits use the graphical symbols of IEC 60617 (or the IEEE equivalents the venue uses);
  the built-in electrical group has the common ones.
- Signal chains show a real waveform or spectrum at the points where the processing changes it.
- Black line work on white, one accent colour for the contribution, Times type, square corners.
  IEEE asks for type of about 9 to 10 pt at final size, which limits how much fits.
- Compositions that suit: `cycle` for loops, `pipeline` for signal chains, `tower` for protocol
  stacks.
- Avoid: rounded pastel panels around a control loop; coloured arrows without a meaning.

## 4. Mechanical, civil, manufacturing and energy engineering

- The object comes first: the rig, the specimen, the structure or the plant in the middle of the
  figure, as a photograph or a clean schematic, with call-outs for the instrumented points.
- Experimental procedures are flows with the conditions stated on the steps (load, temperature,
  rate, duration). Process plants follow the flow-diagram symbols of the discipline; instrumented
  diagrams follow ISA-5.1.
- Dimensions and units are given in the figure when they matter to reproduction: `measure` draws
  a dimension line, `leader` a call-out with a dot, `polygon` a zone or an outline drawn to scale.
- Compositions that suit: `centre`, `pipeline`, `tiers` for energy systems, `timeline` for test
  schedules.
- Sober colour; grey for structure, one colour for the measured quantity or the new component.

## 5. Chemistry, chemical engineering and materials

- Synthesis and treatment routes are pipelines with the reagents and conditions written on the
  arrows and the product at the end; characterisation is a row of small result panels.
- Structures are drawn with a chemical drawing program and embedded as pictures (`img`); do not
  approximate molecules with boxes and lines.
- Multi-panel figures with lettered panels are the norm in materials journals: schematic,
  micrograph, spectrum, property.
- Compositions that suit: `pipeline`, `grid` with `letter` panels, `centre` for a device stack.
- Colour encodes the material or the phase and is kept through all figures of the paper.

## 6. Biology, biomedicine and laboratory protocols

- Workflows run from sample to read-out with the real numbers of samples at each step; pathway
  and interaction diagrams follow the Systems Biology Graphical Notation where the journal
  expects it.
- Lettered multi-panel figures in sans-serif type, with small type (5 to 7 pt in Nature-family
  journals, 6 to 8 pt in Cell Press) and thin lines.
- Micrographs and gels are real pictures with scale bars; they are never redrawn.
- Colour-blind-safe palettes are expected; red against green is avoided.
- Compositions that suit: `grid` with `letter` panels, `pipeline`, `timeline` for study designs.

## 7. Medicine, clinical research and public health

- Participant flow is the central figure and several standards prescribe it: CONSORT for
  randomised trials (enrolment, allocation, follow-up, analysis, with the numbers and the reasons
  for exclusion), STARD for diagnostic accuracy studies, and STROBE recommends a flow diagram for
  observational studies. Check the current version of the standard for the exact boxes.
- The arithmetic must close: the numbers in the side boxes account for every difference between
  one box and the next.
- Plain rectangles, black lines, sans-serif type, no icons, little or no colour. The Lancet and
  NEJM redraw figures in-house, so clarity matters more than finish.
- Study designs are timelines of visits and assessments; care pathways are flowcharts with
  decision points.
- For models built on clinical data, show the cohort (n, sites, period) before the model, and
  the outcome definition; readers judge the data before the architecture.
- Compositions that suit: `flowchart`, `timeline`, `branches` for the arms of a trial.

## 8. Psychology, education, management and the social sciences

- Conceptual and structural models follow the convention of the method: latent variables as
  ellipses, observed variables as rectangles, single-headed arrows for hypothesised effects,
  double-headed for covariances, dashed for paths that were not significant. Hypothesis numbers
  and standardised coefficients with their significance sit on the paths; R² sits at the
  endogenous constructs.
- Moderators point at a path, not at a construct. Control variables are listed apart.
- Research designs (mixed methods, action research, design-based research) are flows or cycles
  with the instruments and the sample sizes at each phase.
- Plain shapes, serif type, little colour; colour may distinguish the groups of constructs.
- Compositions that suit: `model`, `cycle`, `timeline`, `flowchart`.
- Avoid: icons of people and light bulbs; three-dimensional effects; arrows without hypotheses.

## 9. Linguistics, corpus studies and the humanities

- The material is text, so show text: a real example sentence with the annotated spans, the
  labels of the scheme, a line from the corpus with its markup.
- Annotation and corpus-building procedures are pipelines with the counts at each step (texts,
  tokens, annotators, agreement).
- Analytical frameworks are small trees or matrices of categories with one example per category.
- Restrained colour: one colour for the phenomenon studied, grey for the rest. Serif type suits
  most venues.
- Compositions that suit: `pipeline`, `tree`, `matrix`, `overview+zoom` when a model is involved.

## 10. Environment, agriculture and earth sciences

- The place matters: a map of the study area or the sampling sites often belongs in the first
  figure, with the method beside it. Embed the map as a picture.
- Workflows run from field sampling through laboratory steps to analysis, with the numbers of
  sites, samples and replicates.
- Cycles (water, nutrients, carbon) and budgets are drawn as cycles or as stocks with flows;
  a budget whose flows split and merge reads best as bands of proportional width (`band`).
- Palettes taken from the subject (earth, water, vegetation) read naturally; keep them muted.
- Compositions that suit: `centre`, `pipeline`, `cycle`, `tiers` for sensing systems, `tree` and
  `matrix` for methods.

## 11. Economics, finance and business

- Conceptual frameworks relate a small number of constructs; the same conventions as section 8
  apply when the model is estimated.
- Empirical strategies are shown as a timeline of the events and windows (estimation window,
  event window, treatment date) or as a flow from the sample through the filters to the final
  panel, with the number of firms or observations at each filter.
- Market and supply-chain structures are hubs or tiers with the flows of goods, money and
  information distinguished by line style.
- Sober, mostly monochrome; journals in these fields print many figures in greyscale, so the
  figure must survive without colour.

## 12. Reviews in any field

- The selection of studies is reported with the PRISMA flow diagram (identification, screening,
  included, with the numbers and the reasons for exclusion). Use the layout of the current PRISMA
  statement; the numbers must add up.
- Taxonomies are trees or column layouts with one coloured header per branch; a companion matrix
  compares the branches by properties.
- Timelines of the field show the landmark methods by year.
- Compositions that suit: `flowchart`, `tree`, `matrix`, `timeline`.

## When the field is not listed

Open three recent articles of the target journal, look at the first figure of each, and write
down what they share: containers or none, colour or line work, serif or sans-serif, icons or
plain shapes, lettered panels or one diagram. Those shared habits are the conventions of the
venue. The design choices that remain are yours.
