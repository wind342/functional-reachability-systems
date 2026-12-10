# Evidence

The compact and full evidence archives are distributed through the
[`v1r4` GitHub release](https://github.com/wind342/functional-reachability-systems/releases/tag/v1r4).

The compact reviewer package contains the complete manuscript-anchor inputs and
the files required by its package validator. The full archive adds the selected
checkpoint, optimizer-state, trajectory, and run-output trees. The full ZIP is
split into transport parts because a single GitHub release asset must remain
below the platform's per-file limit. The split does not alter the ZIP bytes.

Use `../scripts/join_full_evidence.py` to reconstruct the original archive, then
check it against `RELEASE_SHA256SUMS.txt`.

## CFQ supplement

[Current paper and supplementary evidence](https://github.com/wind342/functional-reachability-systems/releases/tag/v1r5-supplement). Extract the supplement and run `python verify_supplement.py`; `python reproduce_probe.py` repeats inference on CUDA. Base archives are unchanged.
