# Functional Reachability Systems v5: generalization probes

This revision adds read-only probes of the previously selected CFQ model.
The architecture / data / optimization organization and all prior figures remain.
The original v4 figure revision is preserved in
`../functional_reachability_systems_v4_figfix/`; every predecessor file is
recorded in `PREDECESSOR_SHA256.json`.

The selected 2,043,832-parameter checkpoint satisfies all 7,316 supplied queries.
Without further training, it also gives 256/256 exact outputs on new attribute
orders and 252/256 on new action combinations. Entity rebinding gives 42/256.
All 768 new questions are absent from both preceding pools; 705 supplied source
questions remain exact. The main query table, abstract, conclusion, and appendix
report these distinct readouts together.

## Build and checks

```powershell
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
python validate_manuscript.py
python validate_generalization.py
python render_inspect.py
```

`validate_manuscript.py` retains the original evidence checks, including
`validate_functional_training.py`. `validate_generalization.py` recounts the new
outputs directly, checks exclusion against both pools, and checks source hashes.
`SOURCE_DATA.md` maps the added claims to the experiment and actual readouts.
No model training, evidence-package replacement, or remote publication is part
of this manuscript revision.
