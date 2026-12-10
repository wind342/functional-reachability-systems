# Functional Reachability Systems v3

This directory contains the data-first revision of the Functional Reachability
Systems manuscript. The paper is organized around three scientific objects:

1. architecture supplies the reachable function family;
2. jointly active data constraints determine the surviving function;
3. optimization finds that function and controls residence after acquisition.

The data component is organized as four operations: target variation, target
invariance, recursive sequential closure, and joint active-pool closure. The
manuscript distinguishes the complete theory from its finite anchored sequence
implementation.

Within the architecture section, the evidence follows the historical sequence
from the exact paired cell through Reach1, Reach1.5, and Reach2. Within the data
section, the intervention sequence moves from an available-but-ignorable input,
to counterfactual necessity, functional anchors, minimal bridges, full-factorial
closure, readout-scoped balanced constraints, controlled surface freedom, and
the matched random/pretrained acquisition experiments. Failed
interventions are retained only when they remove a competing explanation for a
later result.

The preceding v2 manuscript remains unchanged in
`../functional_reachability_systems_v2/`.

## Build

```powershell
python figures/build_fig8_data_determination.py
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
python validate_manuscript.py
```

The figure builder reads archived JSON ledgers directly and writes the plotted
tables to `figure_data/`. The manuscript validator recomputes headline values
from the source ledgers and checks the independent validation reports for the
matched-width and pretrained-relearning experiments.
