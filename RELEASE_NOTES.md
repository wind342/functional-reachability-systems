# Current manuscript and CFQ supplement

The current 22-page manuscript adds exact generation on new attribute orders
(256/256), action combinations (252/256), and entity rebinding (42/256), using
the original selected checkpoint without additional training. The supplied
7,316-query specification and 705 original probe anchors remain exact.

Release v1r7-supplement contains:
- Functional_Reachability_Systems.pdf
- FRS_CFQ_Functional_Generalization_Supplement.zip (148 files; 72.17 MB)
- SHA256SUMS.txt

The supplement includes control groups, source pools, complete outputs, three
model/optimizer state files, inference code, a standalone count/hash validator,
and the revised manuscript source. Model loading uses weights_only=True.

The v1r4 reviewer package and four full-evidence parts are unchanged. Their
embedded 16-page paper is historical. The full archive remains
285d0d628e6d93aa5e02e9a59ad44d48b304abd3b34ce3b959d2d9333d2b7589.

See evidence/CURRENT_SHA256SUMS.txt for current paper/supplement checksums and
evidence/RELEASE_SHA256SUMS.txt for the original base-release checksums.

This revision connects generalization to the four functional data controls in
Section 3.3 and a compact method--evidence table. The conclusion states the
connection to unsupplied inputs. The preceding wording clarifications remain.
All experimental files, checkpoints, figures, and numerical results are unchanged.
